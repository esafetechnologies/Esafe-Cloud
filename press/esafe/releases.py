import json

import frappe
from frappe.model.document import Document
from frappe.utils import now_datetime

from press.esafe.access import require_admin, require_enabled


def bench_manifest(bench):
	if bench.status != "Active":
		frappe.throw("Select an active, prepared bench")
	return sorted(
		[{"app": row.app, "release": row.release, "hash": row.hash} for row in bench.apps],
		key=lambda row: row["app"],
	)


def manifest_fingerprint(manifest):
	commits = [{"app": row["app"], "hash": row["hash"]} for row in manifest]
	return frappe.utils.sha256_hash(json.dumps(commits, sort_keys=True))


class ReleaseTrack(Document):
	def validate(self):
		bench = frappe.get_doc("Bench", self.bench)
		manifest = bench_manifest(bench)
		source = next((row for row in manifest if row["app"] == self.source_app), None)
		if not source:
			frappe.throw("The selected application is not installed on this bench")
		product = frappe.get_doc("ESAFE App", self.app)
		if self.source_app not in {row.app for row in product.apps}:
			frappe.throw("The application to test must be included in the catalog app's required apps")
		previous = self.get_doc_before_save()
		fingerprint = manifest_fingerprint(manifest)
		if previous and self.status != previous.status and not self.flags.release_action:
			frappe.throw("Use the release validation and promotion actions")
		identity_changed = previous and any(
			self.get(field) != previous.get(field) for field in ("app", "channel", "source_app", "bench")
		)
		if previous and previous.sandbox_service and identity_changed:
			frappe.throw("A track with a sandbox cannot change its app, channel, source app or bench")
		if not previous or fingerprint != previous.fingerprint or identity_changed:
			self.status = "Unverified"
			self.validated_fingerprint = self.verified_by = self.verified_at = None
		self.app_release, self.fingerprint = source["release"], fingerprint
		self.manifest = json.dumps(manifest, sort_keys=True)

	def assert_current(self):
		manifest = bench_manifest(frappe.get_doc("Bench", self.bench))
		if manifest_fingerprint(manifest) != self.fingerprint:
			frappe.throw("The bench release changed. Save the track and validate the new version first.")

	def mark_validated(self, notes):
		require_admin()
		frappe.db.get_value(self.doctype, self.name, "name", for_update=True)
		self.reload()
		self.assert_current()
		if self.channel == "Live" or not self.sandbox_service:
			frappe.throw("Validate a Development or Beta track with a ready sandbox site")
		service = frappe.get_doc("ESAFE Service", self.sandbox_service)
		if (
			service.release_track != self.name
			or frappe.db.get_value("Site", service.site, "bench") != self.bench
		):
			frappe.throw("Create or update the sandbox on this track's current bench before validation")
		if (
			not service.ready_at
			or service.staff_hold
			or frappe.db.get_value("Site", service.site, "status") != "Active"
		):
			frappe.throw("The sandbox must be ready and active before recording validation")
		if not isinstance(notes, str) or len(notes.strip()) < 20:
			frappe.throw("Record validation evidence, test results and known issues (at least 20 characters)")
		self.status, self.validated_fingerprint = "Validated", self.fingerprint
		self.verified_by, self.verified_at = frappe.session.user, now_datetime()
		self.validation_notes = notes.strip()
		self.flags.release_action = True
		self.save()
		self.add_comment("Info", f"Manual validation recorded by {frappe.session.user}; evidence: {notes}")


def create_sandbox(track_name, site_name):
	require_enabled()
	require_admin()
	frappe.db.get_value("ESAFE Release Track", track_name, "name", for_update=True)
	track = frappe.get_doc("ESAFE Release Track", track_name)
	track.assert_current()
	if track.channel == "Live" or not track.sandbox_isolation_confirmed:
		frappe.throw("Choose Development or Beta and confirm sandbox integration isolation")
	if track.sandbox_service:
		frappe.throw("This track already has a sandbox. Use a new track or manage the existing site.")
	settings = frappe.get_cached_doc("ESAFE Cloud Settings")
	if not settings.sandbox_team:
		frappe.throw("Configure an internal sandbox team in ESAFE Cloud Settings")
	team = frappe.get_doc("Team", settings.sandbox_team)
	if not team.enabled or frappe.get_cached_value("User", team.user, "user_type") != "System User":
		frappe.throw("Sandbox ownership must be an enabled internal staff team")
	product = frappe.get_doc("ESAFE App", track.app)
	if not product.domain or not product.site_plan or not product.apps:
		frappe.throw("Configure the app's root domain, resource plan and dependencies first")
	if product.runtime != "Frappe" or track.bench == product.bench:
		frappe.throw("Prepare a separate Frappe sandbox bench; do not use the app's live bench")
	from press.esafe.provisioning import create_frappe_site, validate_request

	frappe.db.get_value("Team", team.name, "name", for_update=True)
	validate_request(team.name, site_name)
	service = frappe.get_doc(
		{
			"doctype": "ESAFE Service",
			"team": team.name,
			"app": product.name,
			"requested_name": site_name,
			"currency": "USD",
			"interval": "Monthly",
			"environment": track.channel,
			"release_track": track.name,
		}
	).insert(ignore_permissions=True)
	product.bench = track.bench
	product.validate_target()
	site = create_frappe_site(service, product)
	service.site = site.name
	service.save_state()
	track.sandbox_service = service.name
	track.save()
	track.add_comment(
		"Info", f"Clean {track.channel} sandbox requested by {frappe.session.user}: {site.name}"
	)
	return {"site": site.name, "service": service.name}


def promote_release(beta_name, live_name, reason):
	require_enabled()
	require_admin()
	for name in sorted({beta_name, live_name}):
		frappe.db.get_value("ESAFE Release Track", name, "name", for_update=True)
	beta = frappe.get_doc("ESAFE Release Track", beta_name)
	live = frappe.get_doc("ESAFE Release Track", live_name)
	beta.assert_current()
	live.assert_current()
	if beta.channel != "Beta" or live.channel != "Live" or beta.app != live.app:
		frappe.throw("Select Beta and Live tracks for the same catalog app")
	if beta.status != "Validated" or beta.validated_fingerprint != live.fingerprint:
		frappe.throw("The live bench must contain exactly the app releases validated in Beta")
	if not reason or beta.bench == live.bench:
		frappe.throw("Provide a promotion reason and prepare a separate live bench")
	product = frappe.get_doc("ESAFE App", live.app)
	frappe.db.get_value(product.doctype, product.name, "name", for_update=True)
	product.reload()
	product.bench = live.bench
	product.save()
	live.status, live.validated_fingerprint = "Promoted", beta.validated_fingerprint
	live.verified_by, live.verified_at = frappe.session.user, now_datetime()
	live.validation_notes, live.flags.release_action = beta.validation_notes, True
	live.save()
	live.add_comment(
		"Info",
		f"Catalog promoted by {frappe.session.user}: {reason}. Existing sites require a separately reviewed Press update.",
	)

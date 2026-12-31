"""Recorded deployment stages for staff; never treat a completed build as a deployed bench."""

import frappe
from frappe.utils import now_datetime

from press.esafe.access import require_enabled, require_staff
from press.utils.redact import redact_secrets


def deployment_progress(kind, name):
	require_enabled()
	require_staff()
	if kind not in ("build", "pipeline") or not isinstance(name, str):
		frappe.throw("Select a build or release pipeline")
	if kind == "pipeline":
		return pipeline_progress(name)
	build = frappe.get_doc("Deploy Candidate Build", name)
	benches = frappe.get_all(
		"Bench",
		filters={"candidate": build.deploy_candidate},
		fields=["name", "status", "server"],
		limit_page_length=100,
	)
	steps = [
		{
			"stage": redact_secrets(step.stage),
			"step": redact_secrets(step.step),
			"status": step.status,
			"duration": step.duration,
			"output": redact_secrets(step.output or "")[-6000:],
		}
		for step in build.build_steps
	]
	jobs = (
		frappe.get_all(
			"Agent Job",
			filters={"bench": ["in", [bench.name for bench in benches]], "job_type": "New Bench"},
			fields=["name", "bench", "job_type", "status", "modified"],
			order_by="creation desc",
			limit_page_length=50,
		)
		if benches
		else []
	)
	return {
		"name": name,
		"kind": kind,
		"status": build.status,
		"modified": build.modified,
		"checked_at": now_datetime(),
		"steps": steps,
		"benches": benches,
		"jobs": jobs,
		"provisioning_status": provisioning_status(build.status, benches, bool(build.deploy_after_build)),
		"message": "Build, bench provisioning and site migrations are separate operations. Inspect failures before retrying; an image build alone does not confirm customer sites were updated.",
	}


def provisioning_status(build_status, benches, deploy_requested):
	if not deploy_requested:
		return "Not requested"
	if build_status == "Failure":
		return "Failure"
	if build_status != "Success":
		return "Pending"
	if not benches:
		return "Pending"
	if any(bench.status == "Broken" for bench in benches):
		return "Failure"
	return "Success" if all(bench.status == "Active" for bench in benches) else "Pending"


def pipeline_progress(name):
	pipeline = frappe.get_doc("Release Pipeline", name)
	stages = pipeline.get_steps().get("stages", []) if pipeline.workflow else []
	return {
		"name": name,
		"kind": "pipeline",
		"status": pipeline.status,
		"modified": pipeline.modified,
		"checked_at": now_datetime(),
		"steps": [
			{
				"stage": redact_secrets(stage.get("label") or f"Stage {index + 1}"),
				"step": "",
				"status": stage.get("status") or "Pending",
				"output": "",
			}
			for index, stage in enumerate(stages)
		],
		"benches": [],
		"jobs": [],
		"message": "Pipeline stages come from the recorded workflow. Open the pipeline for task output and site migration details.",
	}

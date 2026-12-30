"""Customer-safe setup progress without credentials or raw command output."""

import frappe
from frappe.utils import get_datetime, now_datetime

PROVISIONING_JOBS = ("New Site", "Add Site to Upstream")
FAILED = {"Failure", "Delivery Failure", "Cancelled"}
PENDING = {"Undelivered", "Pending", "Running"}


def service_progress(service):
	jobs = []
	if service.site:
		jobs = frappe.get_all(
			"Agent Job",
			filters={
				"site": service.site,
				"creation": [">=", service.creation],
				"job_type": ["in", PROVISIONING_JOBS],
			},
			fields=["name", "job_type", "status", "creation", "duration"],
			order_by="creation desc",
			limit_page_length=30,
		)
	latest = {}
	for job in jobs:
		latest.setdefault(job.job_type, job)
	failed = any(job.status in FAILED for job in latest.values())
	active = any(job.status in PENDING for job in latest.values())
	ready = bool(service.ready_at)
	end = get_datetime(service.ready_at) if ready else now_datetime()
	elapsed = max(0, int((end - get_datetime(service.creation)).total_seconds()))
	return {
		"service": service.name,
		"site": service.site,
		"ready": ready,
		"status": service.status,
		"stage": stage_for(ready, failed, active, jobs),
		"delayed": not ready and elapsed >= 600,
		"elapsed_seconds": elapsed,
		"message": "Your internal sandbox is ready."
		if ready and service.environment != "Live"
		else progress_message(ready, failed, elapsed),
		"jobs": [
			{
				"stage": job.job_type,
				"status": job.status,
				"created_at": job.creation,
				"duration": str(job.duration) if job.duration is not None else None,
			}
			for job in reversed(jobs)
		],
	}


def stage_for(ready, failed, active, jobs):
	if ready:
		return "Ready"
	if failed:
		return "Needs staff attention"
	if active:
		return "Provisioning"
	return "Finalizing" if jobs else "Queued"


def progress_message(ready, failed, elapsed):
	if ready:
		return "Your site is ready. Your trial starts from readiness."
	if failed:
		return "A setup step needs our team's attention. Your trial has not started; do not create another site to retry."
	if elapsed >= 600:
		return "Setup is taking longer than expected. Our team can inspect the existing request; your trial has not started."
	return "Preparing your site and installing its apps. Your seven-day trial begins when setup completes."

from press.esafe.access import require_staff
from press.www.cloud import get_context as cloud_context

no_cache = 1


def get_context(context):
	require_staff()
	return cloud_context(context)

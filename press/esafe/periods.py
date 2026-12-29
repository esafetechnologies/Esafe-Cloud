from datetime import datetime, timedelta
from decimal import Decimal, InvalidOperation

from dateutil.relativedelta import relativedelta


def money_minor(amount):
	try:
		value = Decimal(str(amount))
	except (InvalidOperation, TypeError, ValueError) as error:
		raise ValueError("Enter a valid amount") from error
	if not value.is_finite() or value <= 0 or value != value.quantize(Decimal("0.01")):
		raise ValueError("The amount must be positive with at most two decimal places")
	return int(value * 100)


def paid_period(confirmed_at: datetime, current_expiry: datetime | None, interval: str):
	if interval not in ("Monthly", "Yearly"):
		raise ValueError("Choose Monthly or Yearly billing")
	start = max(confirmed_at, current_expiry) if current_expiry else confirmed_at
	return start, start + relativedelta(months=1 if interval == "Monthly" else 12)


def trial_expiry(ready_at: datetime):
	return ready_at + timedelta(days=7)

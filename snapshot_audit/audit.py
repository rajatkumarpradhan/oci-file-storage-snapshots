"""Audit an OCI File Storage snapshot policy.

A snapshot policy is the only thing standing between a file system and a bad
delete, so the settings that decide whether it actually helps are worth
checking: that there is at least one schedule, that the period is one OCI
supports, that each schedule names the field its period needs, that retention
is long enough to be useful and short enough not to cost more than it saves,
and that the policy is actually active.

Offline: reads a JSON document, never calls OCI.

Document shape:

  {"timezone": "UTC",
   "policy_active": true,
   "schedules": [{"name": "daily", "period": "DAILY", "hour_of_day": 2,
                  "retention_duration_in_seconds": 604800}]}

NOTE: the bundled sample is simulated, hand-written data, not an OCI export.
"""

import json
import sys

PERIODS = ("HOURLY", "DAILY", "WEEKLY", "MONTHLY")
WEEKDAYS = ("MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY", "SATURDAY", "SUNDAY")
MAX_RETENTION = 30 * 24 * 3600  # 30 days
MIN_RETENTION = 24 * 3600  # one day


def validate_timezone(value):
    """Return problems with the policy timezone."""
    if not isinstance(value, str) or not value.strip():
        return ["timezone must be a non-empty string, for example UTC"]
    if value.strip().upper() == "LOCAL":
        return ["timezone 'LOCAL' is ambiguous; name the zone explicitly"]
    return []


def validate_schedule(schedule, seen_names):
    """Return problems with one schedule block."""
    if not isinstance(schedule, dict):
        return ["every schedule must be a JSON object"]
    problems = []
    name = schedule.get("name")
    if not isinstance(name, str) or not name.strip():
        problems.append("a schedule is missing its name")
    elif name in seen_names:
        problems.append("schedule name %r is used twice" % name)
    else:
        seen_names.add(name)

    period = schedule.get("period")
    if period not in PERIODS:
        problems.append("schedule %r has unsupported period %r" % (name, period))
        return problems

    hour = schedule.get("hour_of_day")
    if period in ("DAILY", "WEEKLY", "MONTHLY"):
        if not isinstance(hour, int) or isinstance(hour, bool) or not 0 <= hour <= 23:
            problems.append("schedule %r needs hour_of_day between 0 and 23" % name)
    if period == "WEEKLY":
        day = schedule.get("day_of_week")
        if day not in WEEKDAYS:
            problems.append("schedule %r is WEEKLY and needs a day_of_week" % name)
    if period == "MONTHLY":
        day = schedule.get("day_of_month")
        if not isinstance(day, int) or isinstance(day, bool) or not 1 <= day <= 31:
            problems.append("schedule %r is MONTHLY and needs day_of_month between 1 and 31" % name)

    retention = schedule.get("retention_duration_in_seconds")
    if not isinstance(retention, int) or isinstance(retention, bool):
        problems.append("schedule %r needs retention_duration_in_seconds as an integer" % name)
    elif retention <= 0:
        problems.append("schedule %r has a non-positive retention" % name)
    elif retention < MIN_RETENTION:
        problems.append("schedule %r keeps snapshots for less than a day" % name)
    elif retention > MAX_RETENTION:
        problems.append("schedule %r keeps snapshots for more than 30 days" % name)
    return problems


def audit_document(doc):
    """Audit a parsed snapshot policy document and return a list of findings."""
    findings = []
    findings.extend(validate_timezone(doc.get("timezone")))
    schedules = doc.get("schedules")
    if not isinstance(schedules, list) or not schedules:
        findings.append("a snapshot policy with no schedules protects nothing")
        return findings
    seen = set()
    for schedule in schedules:
        findings.extend(validate_schedule(schedule, seen))
    if doc.get("policy_active") is False:
        findings.append("the policy exists but is not active, so no snapshot is ever taken")
    return findings


def handle(raw):
    """Entry point: raw JSON text -> result dict."""
    try:
        doc = json.loads(raw)
    except (TypeError, ValueError):
        return {"ok": False, "error": "invalid JSON"}
    if not isinstance(doc, dict):
        return {"ok": False, "error": "document must be a JSON object"}
    findings = audit_document(doc)
    return {"ok": True, "verdict": "pass" if not findings else "fail", "findings": findings}


if __name__ == "__main__":
    print(json.dumps(handle(sys.stdin.read()), indent=2, sort_keys=True))

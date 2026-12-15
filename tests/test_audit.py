import json
import unittest

from snapshot_audit import audit

GOOD = {
    "timezone": "UTC",
    "policy_active": True,
    "schedules": [
        {"name": "daily", "period": "DAILY", "hour_of_day": 2, "retention_duration_in_seconds": 604800},
        {"name": "weekly", "period": "WEEKLY", "day_of_week": "SUNDAY", "hour_of_day": 3, "retention_duration_in_seconds": 1209600},
    ],
}


def good():
    return json.loads(json.dumps(GOOD))


class TestHandle(unittest.TestCase):
    def test_invalid_json(self):
        self.assertEqual(audit.handle("{")["error"], "invalid JSON")

    def test_non_object(self):
        self.assertEqual(audit.handle("[]")["error"], "document must be a JSON object")

    def test_good_passes(self):
        self.assertEqual(audit.handle(json.dumps(GOOD))["verdict"], "pass")

    def test_sample_file_passes(self):
        with open("samples/snapshot_policy.json", encoding="utf-8") as handle_in:
            self.assertEqual(audit.handle(handle_in.read())["verdict"], "pass")


class TestTimezone(unittest.TestCase):
    def test_missing(self):
        doc = good()
        del doc["timezone"]
        self.assertTrue(any("timezone" in f for f in audit.audit_document(doc)))

    def test_local_is_ambiguous(self):
        doc = good()
        doc["timezone"] = "LOCAL"
        self.assertTrue(any("ambiguous" in f for f in audit.audit_document(doc)))


class TestSchedules(unittest.TestCase):
    def test_no_schedules(self):
        doc = good()
        doc["schedules"] = []
        self.assertEqual(audit.audit_document(doc), ["a snapshot policy with no schedules protects nothing"])

    def test_missing_schedules_key(self):
        self.assertTrue(audit.audit_document({"timezone": "UTC"}))

    def test_unsupported_period(self):
        doc = good()
        doc["schedules"][0]["period"] = "FORTNIGHTLY"
        self.assertTrue(any("unsupported period" in f for f in audit.audit_document(doc)))

    def test_missing_name(self):
        doc = good()
        del doc["schedules"][0]["name"]
        self.assertTrue(any("missing its name" in f for f in audit.audit_document(doc)))

    def test_duplicate_name(self):
        doc = good()
        doc["schedules"][1]["name"] = "daily"
        self.assertTrue(any("used twice" in f for f in audit.audit_document(doc)))

    def test_schedule_not_object(self):
        doc = good()
        doc["schedules"] = ["daily"]
        self.assertIn("every schedule must be a JSON object", audit.audit_document(doc))


class TestPeriodFields(unittest.TestCase):
    def test_daily_needs_hour(self):
        doc = good()
        del doc["schedules"][0]["hour_of_day"]
        self.assertTrue(any("hour_of_day" in f for f in audit.audit_document(doc)))

    def test_hour_out_of_range(self):
        doc = good()
        doc["schedules"][0]["hour_of_day"] = 24
        self.assertTrue(any("hour_of_day" in f for f in audit.audit_document(doc)))

    def test_weekly_needs_day(self):
        doc = good()
        del doc["schedules"][1]["day_of_week"]
        self.assertTrue(any("day_of_week" in f for f in audit.audit_document(doc)))

    def test_weekly_rejects_bad_day(self):
        doc = good()
        doc["schedules"][1]["day_of_week"] = "FUNDAY"
        self.assertTrue(any("day_of_week" in f for f in audit.audit_document(doc)))

    def test_monthly_needs_day_of_month(self):
        doc = good()
        doc["schedules"] = [{"name": "monthly", "period": "MONTHLY", "hour_of_day": 4, "retention_duration_in_seconds": 604800}]
        self.assertTrue(any("day_of_month" in f for f in audit.audit_document(doc)))

    def test_monthly_accepts_valid_day(self):
        doc = good()
        doc["schedules"] = [{"name": "monthly", "period": "MONTHLY", "hour_of_day": 4, "day_of_month": 15, "retention_duration_in_seconds": 604800}]
        self.assertEqual(audit.audit_document(doc), [])

    def test_hourly_needs_no_hour(self):
        doc = good()
        doc["schedules"] = [{"name": "hourly", "period": "HOURLY", "retention_duration_in_seconds": 172800}]
        self.assertEqual(audit.audit_document(doc), [])


class TestRetention(unittest.TestCase):
    def test_non_integer(self):
        doc = good()
        doc["schedules"][0]["retention_duration_in_seconds"] = "604800"
        self.assertTrue(any("as an integer" in f for f in audit.audit_document(doc)))

    def test_non_positive(self):
        doc = good()
        doc["schedules"][0]["retention_duration_in_seconds"] = 0
        self.assertTrue(any("non-positive" in f for f in audit.audit_document(doc)))

    def test_under_a_day(self):
        doc = good()
        doc["schedules"][0]["retention_duration_in_seconds"] = 3600
        self.assertTrue(any("less than a day" in f for f in audit.audit_document(doc)))

    def test_over_thirty_days(self):
        doc = good()
        doc["schedules"][0]["retention_duration_in_seconds"] = 90 * 24 * 3600
        self.assertTrue(any("more than 30 days" in f for f in audit.audit_document(doc)))


class TestActive(unittest.TestCase):
    def test_inactive_policy(self):
        doc = good()
        doc["policy_active"] = False
        self.assertTrue(any("not active" in f for f in audit.audit_document(doc)))


if __name__ == "__main__":
    unittest.main()

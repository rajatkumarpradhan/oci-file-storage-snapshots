# Snapshot policy model

A file system without a snapshot policy has exactly one copy of its data. The
policy is the recovery path, so four things have to be right:

1. **At least one schedule.** A policy with no schedules is a name and nothing
   else. The auditor treats it as a failure, not a warning.
2. **A period OCI supports.** `HOURLY`, `DAILY`, `WEEKLY`, `MONTHLY`. Anything
   else will not apply.
3. **The fields that period needs.** Daily needs `hour_of_day`; weekly needs a
   weekday; monthly needs `day_of_month`. A missing field silently produces a
   schedule at a default time nobody chose.
4. **Retention that is useful but bounded.** Under a day is not a recovery
   window. Over 30 days usually costs more in snapshot storage than the data is
   worth, so the auditor flags it for a deliberate decision.

The policy also has to be active. An inactive policy with schedules looks fine
in the console and takes no snapshots.

## Timezone

Schedules carry `time_zone`. `LOCAL` is ambiguous across regions and DST, so the
auditor rejects it and the Terraform pins `UTC`.

## Terraform side

`terraform/modules/snapshots` creates the file system and the policy with a
daily and a weekly schedule, and emits `audit_document`: the same values in the
shape the auditor reads. A `terraform test` asserts both schedules exist, the
timezone is explicit, every schedule has a prefix, and the emitted document
says the policy is active.

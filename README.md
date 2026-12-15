# oci-file-storage-snapshots

Terraform for an OCI File Storage file system with a snapshot policy (daily
plus weekly), and a stdlib-only auditor that fails a review when the policy
would not actually protect the data: no schedules, an unsupported period, a
missing day or hour for the period, retention under a day or over 30 days, an
ambiguous `LOCAL` timezone, or a policy that exists but is inactive.

## What is in here

```
snapshot_audit/audit.py                        snapshot policy auditor (stdlib only)
samples/snapshot_policy.json                   simulated sample document
tests/test_audit.py                            24 unittest cases
terraform/modules/snapshots/                   file system + snapshot policy
terraform/environments/dev/                    dev wiring, providers, tfvars example
terraform/environments/dev/tests/              terraform test asserting the policy shape
docs/policy-model.md                           the four things a policy has to get right
.github/workflows/ci.yml                       CI: terraform + python 3.10/3.11/3.12
```

## The design

- `oci_file_storage_file_system` on a named availability domain.
- `oci_file_storage_filesystem_snapshot_policy` with two schedules: `daily` at
  02:00 UTC keeping 7 days, and `weekly` on Sunday at 03:00 UTC keeping 14
  days. Both pin `time_zone = "UTC"` rather than `LOCAL`.
- Retention is a variable with validation between 1 and 30 days, so an
  out-of-range value fails at plan time instead of at apply.
- The module emits `audit_document`, the same values in the shape the auditor
  reads, and `terraform test` asserts the schedules, timezone and active flag.

## Running it

```bash
python3 -m unittest discover -s tests -v
python3 snapshot_audit/audit.py < samples/snapshot_policy.json
```

```bash
cd terraform/environments/dev
terraform init -backend=false
terraform validate
terraform test
```

For a real plan, copy `terraform.tfvars.example` to `terraform.tfvars`, fill in
your own OCIDs and availability domain, and provide credentials through the
provider's environment variables. `terraform.tfvars` is gitignored.

## What the auditor checks

- Timezone: missing, empty, or `LOCAL`.
- Schedules: none at all, unsupported period, missing or duplicate prefix.
- Period fields: daily/weekly/monthly need `hour_of_day` in 0-23; weekly needs a
  weekday; monthly needs `day_of_month` in 1-31.
- Retention: non-integer, non-positive, under a day, or over 30 days.
- `policy_active: false` with schedules present.

## Deployment status

**Not deployed.** Nothing here has been applied to a real tenancy. The
Terraform is validated and asserted with a mocked provider; the auditor and its
tests run locally and in CI. No file system, snapshot policy, or snapshot was
created, no tenancy credentials are included, and nothing here is an export
from a live tenancy. `samples/snapshot_policy.json` is a hand-written,
simulated document and is labelled as such.

## Tests

- Python: 24 unittest cases covering timezone, schedule shape, period-specific
  fields, retention bounds, the inactive-policy case and malformed input.
- Terraform: 1 `terraform test` apply run with 6 assertions on the created
  policy and the emitted audit document.

## License

MIT

mock_provider "oci" {}

variables {
  tenancy_ocid     = "ocid1.tenancy.oc1..tftestplaceholder"
  compartment_ocid = "ocid1.compartment.oc1..tftestplaceholder"
}

run "policy_covers_daily_and_weekly" {
  command = apply

  assert {
    condition     = output.schedule_summary.count == 2
    error_message = "Expected two schedules: daily and weekly."
  }

  assert {
    condition     = contains(output.schedule_summary.periods, "DAILY")
    error_message = "A daily schedule is required."
  }

  assert {
    condition     = contains(output.schedule_summary.periods, "WEEKLY")
    error_message = "A weekly schedule is required."
  }

  assert {
    condition     = output.schedule_summary.timezone == "UTC"
    error_message = "Schedules should use an explicit timezone."
  }

  assert {
    condition     = output.schedule_summary.every_has_prefix
    error_message = "Every schedule needs a name."
  }

  assert {
    condition     = jsondecode(output.audit_document).policy_active == true
    error_message = "The emitted audit document must say the policy is active."
  }
}

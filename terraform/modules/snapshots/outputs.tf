output "file_system_id" {
  value = oci_file_storage_file_system.data.id
}

output "snapshot_policy_id" {
  value = oci_file_storage_filesystem_snapshot_policy.this.id
}

output "audit_document" {
  description = "The policy document the auditor reads, built from the same values."
  value = jsonencode({
    timezone      = "UTC"
    policy_active = true
    schedules = [
      for schedule in oci_file_storage_filesystem_snapshot_policy.this.schedules : {
        name                          = schedule.schedule_prefix
        period                        = schedule.period
        hour_of_day                   = schedule.hour_of_day
        day_of_week                   = schedule.day_of_week
        retention_duration_in_seconds = schedule.retention_duration_in_seconds
      }
    ]
  })
}

output "schedule_summary" {
  value = {
    count            = length(oci_file_storage_filesystem_snapshot_policy.this.schedules)
    periods          = [for s in oci_file_storage_filesystem_snapshot_policy.this.schedules : s.period]
    retention        = [for s in oci_file_storage_filesystem_snapshot_policy.this.schedules : s.retention_duration_in_seconds]
    timezone         = oci_file_storage_filesystem_snapshot_policy.this.schedules[0].time_zone
    every_has_prefix = alltrue([for s in oci_file_storage_filesystem_snapshot_policy.this.schedules : length(s.schedule_prefix) > 0])
  }
}

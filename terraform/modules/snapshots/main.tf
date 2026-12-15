resource "oci_file_storage_file_system" "data" {
  availability_domain = var.availability_domain
  compartment_id      = var.compartment_ocid
  display_name        = var.file_system_name

  freeform_tags = {
    project = "oci-file-storage-snapshots"
  }
}

resource "oci_file_storage_filesystem_snapshot_policy" "this" {
  availability_domain = var.availability_domain
  compartment_id      = var.compartment_ocid
  display_name        = "${var.file_system_name}-snapshot-policy"

  schedules {
    schedule_prefix               = "daily"
    period                        = "DAILY"
    time_zone                     = "UTC"
    hour_of_day                   = 2
    retention_duration_in_seconds = var.daily_retention_seconds
  }

  schedules {
    schedule_prefix               = "weekly"
    period                        = "WEEKLY"
    time_zone                     = "UTC"
    day_of_week                   = "SUNDAY"
    hour_of_day                   = 3
    retention_duration_in_seconds = var.weekly_retention_seconds
  }
}

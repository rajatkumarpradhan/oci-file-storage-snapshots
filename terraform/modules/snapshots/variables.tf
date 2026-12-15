variable "compartment_ocid" {
  type = string
}

variable "availability_domain" {
  type        = string
  description = "Availability domain for the file system and its snapshot policy."
}

variable "file_system_name" {
  type    = string
  default = "app-data"
}

variable "daily_retention_seconds" {
  type    = number
  default = 604800

  validation {
    condition     = var.daily_retention_seconds >= 86400 && var.daily_retention_seconds <= 2592000
    error_message = "Daily retention must be between 1 and 30 days."
  }
}

variable "weekly_retention_seconds" {
  type    = number
  default = 1209600
}

variable "tenancy_ocid" {
  type = string
}

variable "region" {
  type    = string
  default = "ap-mumbai-1"
}

variable "compartment_ocid" {
  type = string
}

variable "availability_domain" {
  type    = string
  default = "Uocm:AP-MUMBAI-1-AD-1"
}

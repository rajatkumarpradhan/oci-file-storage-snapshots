module "snapshots" {
  source = "../../modules/snapshots"

  compartment_ocid    = var.compartment_ocid
  availability_domain = var.availability_domain
}

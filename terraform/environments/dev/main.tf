module "healthchecks" {
  source = "../../modules/healthchecks"

  compartment_ocid = var.compartment_ocid
  name_prefix      = var.name_prefix
  targets          = var.targets
  freeform_tags    = var.freeform_tags
}

module "monitoring" {
  source = "../../modules/monitoring"

  compartment_ocid = var.compartment_ocid
  name_prefix      = var.name_prefix
  alarm_email      = var.alarm_email
  freeform_tags    = var.freeform_tags
}

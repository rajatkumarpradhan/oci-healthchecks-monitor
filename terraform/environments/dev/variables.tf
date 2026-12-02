variable "region" {
  type        = string
  description = "Home or working OCI region, e.g. ap-mumbai-1."
}

variable "compartment_ocid" {
  type        = string
  description = "Compartment that owns all resources."
}

variable "alarm_email" {
  type        = string
  description = "Email address that receives health alerts."
}

variable "targets" {
  type        = list(string)
  description = "Public https:// URLs to monitor."
}

variable "name_prefix" {
  type        = string
  default     = "hcmon"
  description = "Prefix for display names."
}

variable "freeform_tags" {
  type = map(string)
  default = {
    project     = "oci-healthchecks-monitor"
    environment = "dev"
  }
  description = "Freeform tags applied to created resources."
}

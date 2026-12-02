# Region comes from terraform.tfvars; OCI credentials are only needed for a
# real plan/apply. Offline tests mock the provider entirely.
provider "oci" {
  region = var.region
}

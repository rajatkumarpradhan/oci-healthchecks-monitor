# OCI Health Checks HTTP monitor: probes each target URL from the configured
# global vantage points on an interval. Built-in service, no agents to run.

resource "oci_health_checks_http_monitor" "this" {
  compartment_id = var.compartment_ocid
  display_name   = "${var.name_prefix}-http-monitor"
  protocol       = "HTTPS"
  method         = "GET"

  interval_in_seconds = var.interval_seconds
  timeout_in_seconds  = var.timeout_seconds
  is_enabled          = true
  targets             = var.targets
  vantage_point_names = var.vantage_point_names
  port                = 443
  path                = "/"
  freeform_tags       = var.freeform_tags
}

# Plan/assert surface for mock-provider tests.
output "test_surface" {
  value = {
    protocol      = "HTTPS"
    enabled       = true
    interval      = var.interval_seconds
    target_count  = length(var.targets)
    vantage_count = length(var.vantage_point_names)
    monitor_id    = oci_health_checks_http_monitor.this.id
    monitor_name  = oci_health_checks_http_monitor.this.display_name
  }
}

output "monitor_id" {
  value       = oci_health_checks_http_monitor.this.id
  description = "OCID of the Health Checks HTTP monitor."
}

output "monitor_display_name" {
  value       = oci_health_checks_http_monitor.this.display_name
  description = "Display name of the monitor (used by the alarm query)."
}

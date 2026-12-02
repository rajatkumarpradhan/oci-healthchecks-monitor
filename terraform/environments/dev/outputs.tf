output "monitor_id" {
  value       = module.healthchecks.monitor_id
  description = "OCID of the Health Checks HTTP monitor."
}

output "topic_id" {
  value       = module.monitoring.topic_id
  description = "OCID of the alert notification topic."
}

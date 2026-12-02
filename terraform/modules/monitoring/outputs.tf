output "topic_id" {
  value       = oci_ons_notification_topic.alerts.id
  description = "OCID of the alert notification topic."
}

output "availability_alarm_id" {
  value       = oci_monitoring_alarm.availability.id
  description = "OCID of the availability alarm."
}

output "latency_alarm_id" {
  value       = oci_monitoring_alarm.latency.id
  description = "OCID of the latency alarm."
}

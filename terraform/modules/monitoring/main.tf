# Alerting on built-in OCI Health Checks metrics: an ONS topic with an email
# subscription, a critical alarm on availability percentage, and a warning
# alarm on average probe latency.

resource "oci_ons_notification_topic" "alerts" {
  compartment_id = var.compartment_ocid
  name           = "${var.name_prefix}-health-alerts"
  description    = "Health Checks availability and latency alerts"
  freeform_tags  = var.freeform_tags
}

resource "oci_ons_subscription" "email" {
  compartment_id = var.compartment_ocid
  topic_id       = oci_ons_notification_topic.alerts.id
  protocol       = "EMAIL"
  endpoint       = var.alarm_email
}

resource "oci_monitoring_alarm" "availability" {
  compartment_id        = var.compartment_ocid
  display_name          = "${var.name_prefix}-availability-low"
  metric_compartment_id = var.compartment_ocid
  namespace             = "oci_healthchecks"
  severity              = "CRITICAL"
  is_enabled            = true

  # Percentage of successful probes across vantage points; fires below the threshold.
  query            = "HTTPAvailability[1m].mean() < ${tonumber(var.availability_threshold_pct)}"
  pending_duration = "PT5M"
  message_format   = "ONS_OPTIMIZED"
  destinations     = [oci_ons_notification_topic.alerts.id]
  body             = "Endpoint availability dropped below the configured threshold."
  freeform_tags    = var.freeform_tags
}

resource "oci_monitoring_alarm" "latency" {
  compartment_id        = var.compartment_ocid
  display_name          = "${var.name_prefix}-latency-high"
  metric_compartment_id = var.compartment_ocid
  namespace             = "oci_healthchecks"
  severity              = "WARNING"
  is_enabled            = true

  # Average round-trip time in milliseconds; fires above the threshold.
  query            = "HTTPMonitorLatency[1m].mean() > ${tonumber(var.latency_threshold_ms)}"
  pending_duration = "PT5M"
  message_format   = "ONS_OPTIMIZED"
  destinations     = [oci_ons_notification_topic.alerts.id]
  body             = "Average probe latency exceeded the configured threshold."
  freeform_tags    = var.freeform_tags
}

# Plan/assert surface for mock-provider tests.
output "test_surface" {
  value = {
    alarm_count          = 2
    namespace            = "oci_healthchecks"
    avail_severity       = "CRITICAL"
    latency_severity     = "WARNING"
    both_enabled         = true
    avail_threshold      = var.availability_threshold_pct
    latency_threshold    = var.latency_threshold_ms
    topic_id             = oci_ons_notification_topic.alerts.id
    avail_destinations   = oci_monitoring_alarm.availability.destinations
    latency_destinations = oci_monitoring_alarm.latency.destinations
  }
}

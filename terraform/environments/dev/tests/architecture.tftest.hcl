# Offline architecture tests. The OCI provider is mocked: no credentials, no
# network, no cloud resources. Plan-phase runs assert literal module settings;
# the apply-phase run asserts cross-resource wiring.

mock_provider "oci" {}

variables {
  region           = "ap-mumbai-1"
  compartment_ocid = "ocid1.compartment.oc1..tftest"
  alarm_email      = "alerts@example.com"
  targets          = ["https://app.example.com/health", "https://api.example.com/status"]
}

run "monitor_uses_https_and_probes_all_targets" {
  command = plan

  assert {
    condition     = module.healthchecks.test_surface.protocol == "HTTPS"
    error_message = "monitor must probe over HTTPS"
  }

  assert {
    condition     = module.healthchecks.test_surface.target_count == 2
    error_message = "monitor must probe every configured target"
  }

  assert {
    condition     = module.healthchecks.test_surface.enabled == true
    error_message = "monitor must be enabled"
  }
}

run "monitor_uses_multiple_vantage_points" {
  command = plan

  assert {
    condition     = module.healthchecks.test_surface.vantage_count >= 3
    error_message = "monitor should probe from at least 3 vantage points"
  }

  assert {
    condition     = module.healthchecks.test_surface.interval == 30
    error_message = "default probe interval is 30 seconds"
  }
}

run "availability_alarm_is_critical" {
  command = plan

  assert {
    condition     = module.monitoring.test_surface.avail_severity == "CRITICAL"
    error_message = "availability alarm must be CRITICAL"
  }

  assert {
    condition     = module.monitoring.test_surface.namespace == "oci_healthchecks"
    error_message = "alarms must read the built-in oci_healthchecks metric namespace"
  }

  assert {
    condition     = module.monitoring.test_surface.avail_threshold == 95
    error_message = "availability alarm fires below 95 percent by default"
  }
}

run "latency_alarm_is_warning" {
  command = plan

  assert {
    condition     = module.monitoring.test_surface.latency_severity == "WARNING"
    error_message = "latency alarm must be WARNING, not page-worthy"
  }

  assert {
    condition     = module.monitoring.test_surface.latency_threshold == 800
    error_message = "latency alarm fires above 800 ms by default"
  }
}

run "both_alarms_enabled" {
  command = plan

  assert {
    condition     = module.monitoring.test_surface.both_enabled == true && module.monitoring.test_surface.alarm_count == 2
    error_message = "both alarms must be enabled"
  }
}

run "alarm_thresholds_validate" {
  command = plan

  assert {
    condition     = module.monitoring.test_surface.avail_threshold > 0 && module.monitoring.test_surface.avail_threshold < 100
    error_message = "availability threshold must be a percentage"
  }
}

run "wiring_apply" {
  command = apply

  assert {
    condition     = contains(module.monitoring.test_surface.avail_destinations, module.monitoring.test_surface.topic_id)
    error_message = "availability alarm must deliver to the module's own topic"
  }

  assert {
    condition     = contains(module.monitoring.test_surface.latency_destinations, module.monitoring.test_surface.topic_id)
    error_message = "latency alarm must deliver to the module's own topic"
  }
}

variable "compartment_ocid" {
  type        = string
  description = "Compartment that owns the monitor."
}

variable "name_prefix" {
  type        = string
  description = "Prefix for display names."
}

variable "targets" {
  type        = list(string)
  description = "Public URLs to probe, e.g. https://example.com/health."

  validation {
    condition     = alltrue([for t in var.targets : can(regex("^https://", t))])
    error_message = "every target must be an https:// URL."
  }
}

variable "interval_seconds" {
  type        = number
  default     = 30
  description = "Probe interval in seconds."

  validation {
    condition     = contains([10, 30, 60, 300, 1800], var.interval_seconds)
    error_message = "interval must be one of 10, 30, 60, 300, 1800 seconds."
  }
}

variable "timeout_seconds" {
  type        = number
  default     = 10
  description = "Per-probe timeout in seconds."

  validation {
    condition     = contains([10, 20, 30, 60], var.timeout_seconds)
    error_message = "timeout must be one of 10, 20, 30, 60 seconds."
  }
}

variable "vantage_point_names" {
  type        = list(string)
  default     = ["aws-iad", "aws-lhr", "gcp-asia-east1"]
  description = "Vantage point names the monitor probes from."
}

variable "freeform_tags" {
  type        = map(string)
  default     = {}
  description = "Freeform tags applied to created resources."
}

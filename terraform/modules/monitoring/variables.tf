variable "compartment_ocid" {
  type        = string
  description = "Compartment that owns the topic and alarms."
}

variable "name_prefix" {
  type        = string
  description = "Prefix for display names."
}

variable "alarm_email" {
  type        = string
  description = "Email address subscribed to the alarm topic."

  validation {
    condition     = can(regex("^[^@]+@[^@]+\\.[^@]+$", var.alarm_email))
    error_message = "alarm_email must be a valid email address."
  }
}

variable "availability_threshold_pct" {
  type        = number
  default     = 95
  description = "Alarm fires when availability percentage drops below this over the window."

  validation {
    condition     = var.availability_threshold_pct > 0 && var.availability_threshold_pct < 100
    error_message = "threshold must be between 0 and 100 percent."
  }
}

variable "latency_threshold_ms" {
  type        = number
  default     = 800
  description = "Warning alarm fires when average probe latency exceeds this many milliseconds."
}

variable "freeform_tags" {
  type        = map(string)
  default     = {}
  description = "Freeform tags applied to created resources."
}

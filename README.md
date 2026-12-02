# oci-healthchecks-monitor

Uptime and latency monitoring for public endpoints using only **built-in OCI services**: OCI Health Checks (global vantage points), Monitoring (alarm on availability/latency metrics) and Notifications (ONS topic for alert delivery). Plus a dependency-free Python probe-results reporter that grades raw Health Checks probe output.

## Deployment status (read this first)

Nothing in this repo has been applied to a live OCI tenancy. What has actually run, in CI and locally:

- `terraform fmt`, `init -backend=false`, `validate` and `terraform test` (7 offline architecture tests against the OCI provider's mock mode, Terraform 1.17.2, no cloud credentials)
- Python unit tests (matrix 3.10-3.12) plus a demo run of the probe-results reporter against bundled simulated probe output, clearly labeled as simulated

What has NOT run: no `terraform apply`, no real OCI Health Checks probes, no real alarms fired. Probe-result JSON under `fn/` is **simulated sample data**, written by hand to exercise the reporter; it is labeled as such and is not output from a live OCI service.

## What it does

- **Health Checks** module: an HTTP monitor probing the target endpoints from OCI vantage points on an interval, with a healthy-status validator
- **Monitoring** module: an ONS topic plus an alarm on the Health Checks availability metric, with a latency warning alarm
- **Reporter** (`fn/report/probe_reporter.py`): grades probe results (availability %, p50/p95 latency, per-vantage-point breakdown) from a JSON document of probe samples; pure Python standard library

## Layout

    terraform/
      modules/
        healthchecks/    OCI Health Checks HTTP monitor and probes
        monitoring/      ONS topic + availability and latency alarms
      environments/dev/  composition root + architecture.tftest.hcl (7 offline tests)
    fn/report/           probe-results reporter (Python, dependency-free)
    tests/               Python unit tests (reporter logic + Terraform hygiene)
    .github/workflows/   CI: Python matrix + terraform fmt/init/validate/test

## Local usage (no cloud needed)

    python -m unittest discover -s tests -v
    python fn/report/probe_reporter.py < fn/sample_probe_results.json

Terraform (requires OCI credentials only for a real apply):

    cd terraform/environments/dev
    cp terraform.tfvars.example terraform.tfvars   # fill in your values
    terraform init && terraform plan

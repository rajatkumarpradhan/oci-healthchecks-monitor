import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODULES = ("healthchecks", "monitoring")
TF_DIRS = [os.path.join(ROOT, "terraform", "modules", m) for m in MODULES] + [
    os.path.join(ROOT, "terraform", "environments", "dev")
]

OCID_RE = re.compile(r"ocid1\.[a-z0-9]+\.oc1\.[a-z0-9-]+\.[a-z0-9]{20,}", re.I)


def tf_files():
    for d in TF_DIRS:
        for dirpath, _dirs, files in os.walk(d):
            for f in files:
                if f.endswith(".tf"):
                    yield os.path.join(dirpath, f)


class TestNoSecrets(unittest.TestCase):
    def test_no_real_ocids_committed(self):
        for path in tf_files():
            with open(path) as fh:
                body = fh.read()
            hits = [m for m in OCID_RE.findall(body) if "tftest" not in m]
            self.assertEqual(hits, [], "%s contains a real-looking OCID" % path)

    def test_tfvars_not_committed(self):
        dev = os.path.join(ROOT, "terraform", "environments", "dev")
        self.assertFalse(os.path.exists(os.path.join(dev, "terraform.tfvars")))


class TestStructure(unittest.TestCase):
    def test_every_module_has_versions_and_outputs(self):
        for d in TF_DIRS[:2]:
            for f in ("versions.tf", "outputs.tf", "main.tf", "variables.tf"):
                self.assertTrue(
                    os.path.exists(os.path.join(d, f)),
                    "%s missing %s" % (d, f),
                )

    def test_environment_wires_all_modules(self):
        with open(os.path.join(TF_DIRS[2], "main.tf")) as fh:
            body = fh.read()
        for mod in MODULES:
            self.assertIn('source = "../../modules/%s"' % mod, body)

    def test_monitor_uses_builtin_healthchecks(self):
        with open(os.path.join(ROOT, "terraform", "modules", "healthchecks", "main.tf")) as fh:
            body = fh.read()
        self.assertIn("oci_health_checks_http_monitor", body)
        self.assertIn('"HTTPS"', body)

    def test_alarms_target_healthchecks_namespace(self):
        with open(os.path.join(ROOT, "terraform", "modules", "monitoring", "main.tf")) as fh:
            body = fh.read()
        self.assertIn('"oci_healthchecks"', body)
        self.assertIn("oci_ons_notification_topic", body)

    def test_workflow_exists(self):
        self.assertTrue(
            os.path.exists(os.path.join(ROOT, ".github", "workflows", "ci.yml"))
        )


if __name__ == "__main__":
    unittest.main()

"""Offline privacy regression tests, using synthetic data only."""
import unittest
from console_privacy import scrub, MASK


class PrivacyTests(unittest.TestCase):
    def test_credentials(self):
        for line in (
            "https://demo:sampleXYZ@example.invalid/path",
            "https://sampleXYZ@example.invalid/path",
            "https://example.invalid/path?access_token=sampleXYZ",
            "Authorization: Bearer sampleXYZ",
            "Authorization: Basic sampleXYZ",
            "Set-Cookie: session=sampleXYZ",
            '{"password": "sampleXYZ"}',
            "api_key=sampleXYZ", "api key: sampleXYZ", "Password: sampleXYZ",
            "github_pat_sampleXYZ", "ghp_sampleXYZ", "glpat-sampleXYZ",
            "curl -u test:sampleXYZ", "tool --password sampleXYZ",
            "-----BEGIN PRIVATE KEY-----\nsampleXYZ\n-----END PRIVATE KEY-----",
        ):
            with self.subTest(line=line):
                self.assertNotIn("sampleXYZ", scrub(line))
                self.assertIn(MASK, scrub(line))

    def test_nested_config(self):
        config = {"provider": {"api_key": "sampleXYZ@123"}}
        for value in ("sampleXYZ@123", "sampleXYZ%40123"):
            self.assertNotIn("sampleXYZ", scrub("failed " + value, config))

    def test_display(self):
        for line in ("OSCam r12345", "Progress 65%", "https://example.invalid:8000/path",
                     "S3 /opt/s3", "100% ✓", "Πρόοδος", "C:\\build\\output"):
            self.assertEqual(scrub(line), line)

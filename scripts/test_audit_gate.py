import copy
import datetime
import unittest

from check_container_audit import evaluate


class AuditPolicyTests(unittest.TestCase):
    def setUp(self):
        self.today = datetime.date(2026, 11, 6)
        self.finding = dict(
            VulnerabilityID="CVE-example",
            PkgName="libexample",
            InstalledVersion="1",
            Severity="HIGH",
        )
        self.result = {
            "Class": "os-pkgs",
            "Type": "debian",
            "Vulnerabilities": [self.finding],
        }
        self.report = {
            "Metadata": {
                "OS": {"Family": "debian"},
                "ImageConfig": {"architecture": "amd64"},
            },
            "Results": [self.result],
        }
        entry = dict(
            self.finding,
            Class="os-pkgs",
            Type="debian",
            kind="unfixed",
            reason="Vendor has no fix",
            Architectures=["amd64", "arm64"],
        )
        self.baseline = dict(
            owner="maintainer",
            tracking_issue="issue",
            review_due="2026-11-12",
            findings=[entry],
        )

    def test_known_unfixed_is_reported(self):
        blocked, accepted = evaluate(self.report, self.baseline, self.today)
        self.assertFalse(blocked)
        self.assertEqual(len(accepted), 1)

    def test_new_vulnerability_blocks(self):
        self.finding["VulnerabilityID"] = "CVE-new"
        self.assertTrue(evaluate(self.report, self.baseline, self.today)[0])

    def test_fix_available_blocks(self):
        self.finding["FixedVersion"] = "2"
        self.assertTrue(evaluate(self.report, self.baseline, self.today)[0])

    def test_version_or_severity_change_requires_review(self):
        for field, value in [("InstalledVersion", "2"), ("Severity", "CRITICAL")]:
            report = copy.deepcopy(self.report)
            report["Results"][0]["Vulnerabilities"][0][field] = value
            self.assertTrue(evaluate(report, self.baseline, self.today)[0])

    def test_expiry_blocks_remaining_reviewed_findings(self):
        blocked, accepted = evaluate(self.report, self.baseline, datetime.date(2026, 11, 12))
        self.assertFalse(accepted)
        self.assertIn("expired", blocked[0])

    def test_clean_scan_passes_after_expiry(self):
        self.result["Vulnerabilities"] = []
        self.assertEqual(
            evaluate(self.report, self.baseline, datetime.date(2026, 11, 12)),
            ([], []),
        )

    def test_changed_finding_still_blocks_after_expiry(self):
        self.finding["VulnerabilityID"] = "CVE-new"
        self.assertTrue(evaluate(self.report, self.baseline, datetime.date(2026, 11, 12))[0])

    def test_missing_scan_results_fails_closed(self):
        with self.assertRaises(ValueError):
            evaluate({}, self.baseline, self.today)

    def test_unsupported_kind_fails_closed(self):
        self.baseline["findings"][0]["kind"] = "pip-sbom-only"
        with self.assertRaises(ValueError):
            evaluate(self.report, self.baseline, self.today)

    def test_unreviewed_candidate_fails_closed(self):
        self.baseline["findings"][0]["reason"] = "REQUIRES HUMAN REVIEW: not approved"
        with self.assertRaises(ValueError):
            evaluate(self.report, self.baseline, self.today)

    def test_blocked_label_has_full_identity(self):
        self.finding["FixedVersion"] = "2"
        blocked, _ = evaluate(self.report, self.baseline, self.today)
        for part in (
            "os-pkgs", "debian", "CVE-example", "libexample", "HIGH", "arch=amd64", "fixed-in=2"
        ):
            self.assertIn(part, blocked[0])

    def test_each_architecture_is_judged_on_its_own(self):
        arm64 = copy.deepcopy(self.report)
        arm64["Metadata"]["ImageConfig"]["architecture"] = "arm64"
        self.baseline["findings"][0]["Architectures"] = ["arm64"]
        self.assertFalse(evaluate(arm64, self.baseline, self.today)[0])
        blocked, accepted = evaluate(self.report, self.baseline, self.today)
        self.assertFalse(accepted)
        self.assertIn("not reviewed for this architecture", blocked[0])

    def test_architecture_specific_version_needs_its_own_entry(self):
        # A binNMU (+b1) can exist on one architecture only; it is another identity.
        self.finding["InstalledVersion"] = "1+b1"
        blocked, _ = evaluate(self.report, self.baseline, self.today)
        self.assertIn("new finding", blocked[0])

    def test_missing_architecture_fails_closed(self):
        del self.report["Metadata"]["ImageConfig"]
        with self.assertRaises(ValueError):
            evaluate(self.report, self.baseline, self.today)

    def test_entry_without_architectures_fails_closed(self):
        for value in (None, [], "amd64", [""]):
            baseline = copy.deepcopy(self.baseline)
            if value is None:
                del baseline["findings"][0]["Architectures"]
            else:
                baseline["findings"][0]["Architectures"] = value
            with self.assertRaises(ValueError):
                evaluate(self.report, baseline, self.today)

    def test_duplicate_entry_fails_closed(self):
        self.baseline["findings"].append(copy.deepcopy(self.baseline["findings"][0]))
        with self.assertRaises(ValueError):
            evaluate(self.report, self.baseline, self.today)


if __name__ == "__main__":
    unittest.main()

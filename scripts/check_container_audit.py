"""Block new/fixable findings; retain reviewed, expiring findings in the report.

The Dev Container is built for amd64 and arm64 (Apple silicon). Package names,
versions (binNMU suffixes) and findings can differ between the two images, so
each baseline entry lists the architectures on which it was reviewed, and a
finding is only accepted on one of those architectures.
"""

import datetime
import json
import sys

# Marker written by the documented candidate generator. A candidate is not an
# approved baseline, so the gate refuses it instead of accepting its findings.
UNREVIEWED_MARKER = "REQUIRES HUMAN REVIEW"


def identity(result, finding):
    return tuple(
        [result.get("Class"), result.get("Type")]
        + [
            finding.get(k)
            for k in ("VulnerabilityID", "PkgName", "InstalledVersion", "Severity")
        ]
    )


def architecture(report):
    """Architecture of the scanned image, as Docker names it (amd64, arm64)."""
    arch = (report.get("Metadata", {}).get("ImageConfig") or {}).get("architecture")
    if not arch:
        raise ValueError("Report has no image architecture (Metadata.ImageConfig)")
    return arch


def evaluate(report, baseline, today):
    if not isinstance(report.get("Results"), list) or not report.get(
        "Metadata", {}
    ).get("OS"):
        raise ValueError("Expected a complete Trivy container report with OS metadata")
    arch = architecture(report)
    if not any(r.get("Class") == "os-pkgs" for r in report["Results"]):
        raise ValueError("OS vulnerability scan result is missing")
    if not baseline.get("owner") or not baseline.get("tracking_issue"):
        raise ValueError("Baseline needs an owner and tracking issue")
    review_due = datetime.date.fromisoformat(baseline["review_due"])
    known = {}
    for entry in baseline["findings"]:
        if not entry.get("reason") or entry["kind"] != "unfixed":
            raise ValueError("Every baseline entry needs a supported reason")
        if UNREVIEWED_MARKER in entry["reason"].upper():
            raise ValueError(
                "Baseline contains an unreviewed candidate entry: "
                + " ".join(str(v) for v in identity(entry, entry))
            )
        archs = entry.get("Architectures")
        if not isinstance(archs, list) or not archs or not all(
            isinstance(a, str) and a for a in archs
        ):
            raise ValueError(
                "Every baseline entry needs the architectures it was reviewed on: "
                + " ".join(str(v) for v in identity(entry, entry))
            )
        if identity(entry, entry) in known:
            raise ValueError(
                "Duplicate baseline entry: "
                + " ".join(str(v) for v in identity(entry, entry))
            )
        known[identity(entry, entry)] = entry
    blocked, accepted = [], []
    for result in report["Results"]:
        if result.get("Misconfigurations") or result.get("Secrets"):
            raise ValueError(
                "Unexpected additional scanner findings; review separately"
            )
        for finding in result.get("Vulnerabilities") or []:
            if finding.get("Severity") not in ("HIGH", "CRITICAL"):
                continue
            entry = known.get(identity(result, finding))
            # Full identity plus FixedVersion so a reviewer can act from the log.
            label = " ".join(str(v) for v in identity(result, finding))
            label += " arch=" + arch
            if finding.get("FixedVersion"):
                label += " fixed-in=" + str(finding["FixedVersion"])
            if entry is None:
                blocked.append(label + ": new finding or changed package/severity")
            elif arch not in entry["Architectures"]:
                blocked.append(label + ": not reviewed for this architecture")
            elif entry["kind"] == "unfixed" and finding.get("FixedVersion"):
                blocked.append(label + ": a fix is now available")
            elif today >= review_due:
                blocked.append(label + ": reviewed finding expired; reassess before renewal")
            else:
                accepted.append(label)
    return blocked, accepted


def main():
    try:
        with open(sys.argv[1]) as stream:
            report = json.load(stream)
        with open(sys.argv[2]) as stream:
            baseline = json.load(stream)
        blocked, accepted = evaluate(
            report, baseline, datetime.datetime.now(datetime.timezone.utc).date()
        )
    except (ValueError, KeyError, TypeError, IndexError, OSError) as exc:
        print(f"Audit gate failed: {exc}", file=sys.stderr)
        return 1
    counts = {severity: sum(
        finding.get("Severity") == severity
        for result in report["Results"]
        for finding in result.get("Vulnerabilities") or []
    ) for severity in ("HIGH", "CRITICAL")}
    print(f"Architecture: {architecture(report)}")
    print(f"Raw findings: HIGH={counts['HIGH']}; CRITICAL={counts['CRITICAL']}")
    print(f"Reviewed: {len(accepted)}; blocking: {len(blocked)}")
    print(f"Owner: {baseline['owner']}; review due: {baseline['review_due']}")
    print(f"Tracking: {baseline['tracking_issue']}")
    for finding in blocked:
        print(f"BLOCK: {finding}", file=sys.stderr)
    if accepted:
        print("Outstanding findings remain; see the unfiltered audit artifact.")
    return int(bool(blocked))


if __name__ == "__main__":
    sys.exit(main())

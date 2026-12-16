from pathlib import Path
import pandas as pd
import hashlib
import json
import re
import subprocess
from datetime import datetime, timezone

ROOT = Path(".")
RAW = ROOT / "data" / "raw"
REPORTS = ROOT / "data" / "reports"
DOCS = ROOT / "documentation"
SRC = ROOT / "src"

REPORTS.mkdir(parents=True, exist_ok=True)
DOCS.mkdir(parents=True, exist_ok=True)

# -------------------------------------------------------
# 1. Configuration
# -------------------------------------------------------

EXCLUDED_DIRS = {
    ".venv", "venv", "__pycache__", ".git",
    "node_modules", "models", "dist", "build"
}

TEXT_EXTENSIONS = {
    ".py", ".md", ".txt", ".json", ".yaml",
    ".yml", ".toml", ".ini", ".sql", ".csv"
}

PROVENANCE_PATTERNS = {
    "faker": r"\bFaker\b|from\s+faker|import\s+faker",
    "synthetic_data": r"synthetic|artificial data|simulated data",
    "random_generation": r"np\.random|random\.choice|random\.randint|random\.uniform|random\.seed",
    "sklearn_data_generation": r"make_classification|make_regression|make_blobs",
    "csv_generation": r"to_csv\s*\(|DictWriter|writerow",
    "external_api": r"requests\.(get|post)|httpx\.|urllib\.request|read_csv\s*\(\s*['\"]https?://",
    "database_extraction": r"read_sql|COPY\s+.*FROM|SELECT\s+.*FROM",
    "dataset_download": r"kaggle|wget|curl|download_url|gdown"
}

HISTORICAL_PATTERNS = {
    "effective_dates": r"effective_date|valid_from|valid_to|start_date|end_date",
    "versioning": r"version_id|history_table|historical_snapshot|snapshot_date",
    "event_timestamps": r"created_at|updated_at|event_timestamp|recorded_at",
    "temporal_database": r"temporal table|system_time|valid_time|slowly changing dimension"
}

# -------------------------------------------------------
# 2. Safe project text-file inspection
# -------------------------------------------------------

source_matches = []
historical_matches = []
inspected_files = []
scan_errors = []

for base in [SRC, DOCS, ROOT]:
    if not base.exists():
        continue

    for path in base.rglob("*"):
        if not path.is_file():
            continue

        relative = path.relative_to(ROOT)
        if any(part in EXCLUDED_DIRS for part in relative.parts):
            continue

        if path.suffix.lower() not in TEXT_EXTENSIONS:
            continue

        if path.name.lower() in {
            ".env", "credentials.json", "secrets.json"
        }:
            continue

        # Avoid scanning data files as code/documentation here.
        if "data" in relative.parts:
            continue

        try:
            content = path.read_text(
                encoding="utf-8",
                errors="ignore"
            )

            inspected_files.append(str(relative))

            for category, pattern in PROVENANCE_PATTERNS.items():
                for line_number, line in enumerate(
                    content.splitlines(), start=1
                ):
                    if re.search(pattern, line, re.IGNORECASE):
                        source_matches.append({
                            "file": str(relative),
                            "line": line_number,
                            "category": category,
                            "text": line.strip()[:300]
                        })

            for category, pattern in HISTORICAL_PATTERNS.items():
                for line_number, line in enumerate(
                    content.splitlines(), start=1
                ):
                    if re.search(pattern, line, re.IGNORECASE):
                        historical_matches.append({
                            "file": str(relative),
                            "line": line_number,
                            "category": category,
                            "text": line.strip()[:300]
                        })

        except Exception as exc:
            scan_errors.append({
                "file": str(relative),
                "error": str(exc)
            })

# -------------------------------------------------------
# 3. Raw dataset inventory and cryptographic hashes
# -------------------------------------------------------

raw_inventory = []

if RAW.exists():
    for path in sorted(RAW.glob("*.csv")):
        try:
            digest = hashlib.sha256()
            with path.open("rb") as handle:
                for chunk in iter(lambda: handle.read(1024 * 1024), b""):
                    digest.update(chunk)

            df = pd.read_csv(path, nrows=5)

            raw_inventory.append({
                "file": path.name,
                "bytes": path.stat().st_size,
                "sha256": digest.hexdigest(),
                "columns": list(df.columns),
                "sample_rows_read": len(df),
                "modified_time": datetime.fromtimestamp(
                    path.stat().st_mtime
                ).isoformat()
            })

        except Exception as exc:
            raw_inventory.append({
                "file": path.name,
                "error": str(exc)
            })

# -------------------------------------------------------
# 4. Historical evidence in dataset schemas
# -------------------------------------------------------

schema_evidence = []

for item in raw_inventory:
    if "columns" not in item:
        continue

    for column in item["columns"]:
        lower = column.lower()

        if any(word in lower for word in [
            "effective", "valid_from", "valid_to",
            "version", "snapshot", "history",
            "created_at", "updated_at", "timestamp"
        ]):
            schema_evidence.append({
                "file": item["file"],
                "column": column,
                "possible_role": "Historical or versioning evidence; requires verification"
            })

# -------------------------------------------------------
# 5. Git repository metadata
# -------------------------------------------------------

def git_command(args):
    try:
        result = subprocess.run(
            ["git"] + args,
            capture_output=True,
            text=True,
            timeout=30
        )
        return {
            "returncode": result.returncode,
            "stdout": result.stdout.strip(),
            "stderr": result.stderr.strip()[:500]
        }
    except Exception as exc:
        return {
            "returncode": -1,
            "stdout": "",
            "stderr": str(exc)
        }

git_check = git_command(["rev-parse", "--is-inside-work-tree"])
git_available = git_check["returncode"] == 0

git_info = {
    "repository_available": git_available,
    "latest_commit": None,
    "tracked_raw_files": [],
    "untracked_raw_files": [],
    "recent_commits": [],
    "remote_urls_exposed": False
}

if git_available:
    log = git_command([
        "log", "-5", "--date=iso-strict",
        "--pretty=format:%h|%ad|%s"
    ])

    if log["returncode"] == 0:
        git_info["recent_commits"] = [
            line for line in log["stdout"].splitlines() if line
        ]

    for item in raw_inventory:
        name = item["file"]

        tracked = git_command([
            "ls-files", "--error-unmatch",
            str(Path("data/raw") / name)
        ])

        if tracked["returncode"] == 0:
            git_info["tracked_raw_files"].append(name)
        else:
            git_info["untracked_raw_files"].append(name)

    # Deliberately do not read or display remote URLs:
    # they may contain private credentials.

# -------------------------------------------------------
# 6. Historical availability decisions
# -------------------------------------------------------

feature_decisions = {
    "OrderHour": {
        "decision": "APPROVED",
        "evidence": "Derived from order placement time."
    },
    "OrderMinute": {
        "decision": "APPROVED",
        "evidence": "Derived from order placement time."
    },
    "OrderItemQuantity": {
        "decision": "HOLD",
        "evidence": "Order-item linkage exists, but 259 negative quantities need business interpretation."
    },
    "UnitPrice": {
        "decision": "HOLD",
        "evidence": "Order-item price exists; prediction-time availability and historical meaning need verification."
    },
    "TotalPrice": {
        "decision": "HOLD",
        "evidence": "Four missing values; historical and business semantics not fully established."
    },
    "MenuPreparationTime": {
        "decision": "HOLD",
        "evidence": "Current menu snapshot has no demonstrated historical version."
    },
    "MenuCategory": {
        "decision": "HOLD",
        "evidence": "Historical menu version not demonstrated."
    },
    "MenuPrice": {
        "decision": "HOLD",
        "evidence": "286 differences from order-item UnitPrice; historical validity unverified."
    },
    "PromotionAttributes": {
        "decision": "HOLD",
        "evidence": "Coupon codes match, but historical validity and date interpretation remain unresolved."
    },
    "CustomerProfile": {
        "decision": "HOLD",
        "evidence": "Historical customer snapshots not demonstrated."
    },
    "RestaurantProfile": {
        "decision": "HOLD",
        "evidence": "Historical restaurant snapshots not demonstrated."
    },
    "Traffic": {
        "decision": "HOLD",
        "evidence": "Previously audited observation freshness was inadequate for reliable order-time availability."
    },
    "Weather": {
        "decision": "HOLD",
        "evidence": "Same-day observations do not prove availability at order placement."
    },
    "DeliveryPartnerID": {
        "decision": "REJECT",
        "evidence": "Partner assignment occurs after the chosen prediction point."
    },
    "OrderStatus": {
        "decision": "REJECT",
        "evidence": "Post-order outcome information."
    },
    "CustomerFeedback": {
        "decision": "REJECT",
        "evidence": "Post-delivery information."
    },
    "PaymentOutcome": {
        "decision": "REJECT",
        "evidence": "Payment outcome is not approved at the selected prediction point."
    }
}

# -------------------------------------------------------
# 7. Determine evidence status conservatively
# -------------------------------------------------------

historical_evidence_found = len(historical_matches) > 0
schema_history_found = len(schema_evidence) > 0

provenance_status = (
    "LEADS_FOUND_REQUIRES_MANUAL_VERIFICATION"
    if source_matches
    else "NO_EXPLICIT_PROVENANCE_PATTERN_FOUND"
)

historical_status = (
    "POSSIBLE_HISTORICAL_REFERENCES_FOUND_REQUIRES_VERIFICATION"
    if historical_evidence_found or schema_history_found
    else "NO_EXPLICIT_HISTORICAL_VERSIONING_EVIDENCE_FOUND"
)

report = {
    "phase": "22A",
    "generated_at_utc": datetime.now(timezone.utc).isoformat(),
    "project": "Zomato Business Intelligence and Delivery Time Prediction",
    "prediction_point": "Customer places the order",
    "raw_dataset_inventory": raw_inventory,
    "source_code_and_documentation_files_inspected": len(inspected_files),
    "provenance_status": provenance_status,
    "provenance_code_matches": source_matches,
    "historical_availability_status": historical_status,
    "historical_code_matches": historical_matches,
    "historical_schema_columns": schema_evidence,
    "git": git_info,
    "scan_errors": scan_errors,
    "feature_decisions": feature_decisions,
    "final_conclusion": (
        "No additional feature is approved unless reliable source evidence "
        "establishes availability at order placement. File timestamps, "
        "column presence, and matching IDs alone are insufficient."
    )
}

# -------------------------------------------------------
# 8. Save JSON, CSV and Markdown
# -------------------------------------------------------

json_path = REPORTS / "phase22a_source_provenance_audit.json"
csv_path = REPORTS / "phase22a_raw_dataset_inventory.csv"
matches_path = REPORTS / "phase22a_source_code_evidence.csv"
decision_path = REPORTS / "phase22a_feature_decisions.csv"
doc_path = DOCS / "phase22a_source_provenance_decision.md"

json_path.write_text(
    json.dumps(report, indent=4, default=str),
    encoding="utf-8"
)

pd.DataFrame(raw_inventory).to_csv(csv_path, index=False)
pd.DataFrame(source_matches).to_csv(matches_path, index=False)
pd.DataFrame([
    {
        "feature": name,
        "decision": value["decision"],
        "evidence": value["evidence"]
    }
    for name, value in feature_decisions.items()
]).to_csv(decision_path, index=False)

markdown = f"""# Phase 22A – Source Provenance and Historical Availability

## Objective

Investigate dataset provenance and determine whether source evidence
supports additional predictors at the order-placement prediction point.

## 1. Provenance scan

- Documentation/source files inspected: {len(inspected_files)}
- Provenance status: {provenance_status}
- Matching source-code/documentation lines: {len(source_matches)}

A keyword match is a lead, not proof that the final dataset was
generated by that process.

## 2. Historical availability scan

- Historical status: {historical_status}
- Code/documentation matches: {len(historical_matches)}
- Possible historical schema columns: {len(schema_evidence)}

No historical feature is approved solely because a matching term
or column name exists.

## 3. Raw dataset inventory

Raw CSV files inspected: {len(raw_inventory)}

Each successfully inspected file has a SHA-256 hash in the JSON
and CSV reports. These hashes identify the inspected file contents;
they do not establish authorship or original source.

## 4. Git evidence

Repository available: {git_available}

Tracked raw files: {len(git_info['tracked_raw_files'])}
Untracked raw files: {len(git_info['untracked_raw_files'])}

Git history and tracking status provide repository context only.
They do not independently establish the dataset's original provenance.

## 5. Feature eligibility

Only OrderHour and OrderMinute remain approved.

All other candidate features remain held or rejected as listed in
phase22a_feature_decisions.csv.

## 6. Final conclusion

{report['final_conclusion']}

## 7. Governance

- Raw datasets were read only.
- No dataset values were changed.
- No model was retrained.
- The first experiment's reserved test results remain frozen.
- File modification times are not treated as proof of historical validity.

## 8. Next step

Phase 22B: Manually verify original dataset source, generation
documentation, provenance evidence and historical data contracts.
"""

doc_path.write_text(markdown, encoding="utf-8")

# -------------------------------------------------------
# 9. Print results
# -------------------------------------------------------

print("\nPHASE 22A – SOURCE PROVENANCE AUDIT")
print("=" * 70)

print("\nRAW CSV FILES:", len(raw_inventory))
for item in raw_inventory:
    print(" -", item["file"], "| SHA256:", item.get("sha256", "ERROR"))

print("\nSOURCE FILES INSPECTED:", len(inspected_files))
print("PROVENANCE STATUS:", provenance_status)
print("PROVENANCE MATCHES:", len(source_matches))

print("\nHISTORICAL STATUS:", historical_status)
print("HISTORICAL CODE MATCHES:", len(historical_matches))
print("HISTORICAL SCHEMA COLUMNS:", len(schema_evidence))

print("\nGIT REPOSITORY AVAILABLE:", git_available)
print("TRACKED RAW FILES:", len(git_info["tracked_raw_files"]))
print("UNTRACKED RAW FILES:", len(git_info["untracked_raw_files"]))

print("\nFEATURE DECISIONS:")
for name, value in feature_decisions.items():
    print(f" {name:25} {value['decision']}")

print("\nREPORTS GENERATED:")
for path in [json_path, csv_path, matches_path, decision_path, doc_path]:
    print(" -", path)

print("\nNo raw datasets, processed datasets, analytics tables or models modified.")

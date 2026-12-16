from pathlib import Path
import zipfile
import json

root = Path.cwd().resolve()
destination = root.parent / "Zomato_Business_Intelligence_Submission.zip"

excluded_dirs = {
    ".git", ".venv", "venv", "env", "__pycache__",
    ".pytest_cache", ".ipynb_checkpoints", "node_modules"
}

excluded_names = {
    ".env", "Thumbs.db", ".DS_Store"
}

excluded_suffixes = {".pyc", ".pyo", ".tmp", ".bak"}

included = []
excluded = []

with zipfile.ZipFile(destination, "w", compression=zipfile.ZIP_DEFLATED) as archive:
    for path in root.rglob("*"):
        if not path.is_file():
            continue

        relative = path.relative_to(root)
        parts = set(relative.parts)

        if parts.intersection(excluded_dirs):
            excluded.append(str(relative))
            continue

        if path.name in excluded_names:
            excluded.append(str(relative))
            continue

        if path.suffix.lower() in excluded_suffixes:
            excluded.append(str(relative))
            continue

        if path.name.startswith(".env.") and path.name != ".env.example":
            excluded.append(str(relative))
            continue

        if path.resolve() == destination.resolve():
            continue

        archive.write(path, relative.as_posix())
        included.append(str(relative))

# Verify the archive can be opened and tested.
with zipfile.ZipFile(destination, "r") as archive:
    bad_file = archive.testzip()
    names = archive.namelist()

if bad_file:
    raise RuntimeError(f"ZIP validation failed at: {bad_file}")

if ".env" in names or any(name.startswith(".venv/") for name in names):
    raise RuntimeError("Security validation failed: private environment files found.")

summary = {
    "archive": str(destination),
    "files_included": len(included),
    "files_excluded": len(excluded),
    "zip_size_bytes": destination.stat().st_size,
    "zip_integrity": "PASS",
    "environment_credentials_excluded": True,
    "dataset_redistribution_permission_verified": False,
    "power_bi_dashboard_found_in_prior_audit": True
}

print("\nSUBMISSION PACKAGE SUMMARY")
print("=" * 50)
print(json.dumps(summary, indent=4))
print("\nZIP CONTENTS SAMPLE:")
for name in names[:30]:
    print(name)
print("\nZIP VALIDATION: PASS")


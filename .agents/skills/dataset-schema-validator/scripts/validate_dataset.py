import json
import csv
import sys
import os

VALID_STATUSES = {
    "CONFIRMED_PRIMARY_SOURCE",
    "UNVERIFIED_SEARCH_CLAIM",
    "UNVERIFIED_AGGREGATOR_LEAD",
    "FALSE_POSITIVE_REJECTED",
    "VERIFIED_FALSE_POSITIVE",
    "VERIFIED",
    "FALSE_POSITIVE",
    "PARTIAL",
    "CONFIRMED"
}

ALLOWED_SENTINEL_URLS = {"UNVERIFIABLE", "REJECTED", "N/A", "NONE", ""}

def validate_dataset(filepath):
    print(f"[*] Validating dataset: {filepath}")
    if not os.path.exists(filepath):
        print(f"[!] Error: File does not exist at {filepath}")
        return False

    records = []
    metadata = {}
    if filepath.endswith('.json'):
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
            if isinstance(data, dict):
                metadata = data.get("audit_metadata", {})
                records = data.get("institutions", data.get("records", []))
            elif isinstance(data, list):
                records = data
    elif filepath.endswith('.csv'):
        with open(filepath, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            records = list(reader)
    else:
        print("[!] Unsupported file extension. Use .json or .csv")
        return False

    if metadata:
        print(f"[*] Audit Scope: {metadata.get('title', 'N/A')}")
        print(f"[*] Auditor: {metadata.get('auditor', 'N/A')}")

    print(f"[*] Total records loaded: {len(records)}")
    errors = []
    seen_institutions = set()
    status_counts = {}

    for idx, row in enumerate(records, start=1):
        # 1. Institution Name
        name = row.get("name") or row.get("institution_name")
        if not name or not str(name).strip():
            errors.append(f"Row {idx}: Missing institution name")
        else:
            name_clean = str(name).strip().lower()
            if name_clean in seen_institutions:
                errors.append(f"Row {idx}: Duplicate institution name '{name}'")
            else:
                seen_institutions.add(name_clean)

        # 2. Country
        country = row.get("country")
        if not country or not str(country).strip():
            errors.append(f"Row {idx}: Missing country for '{name}'")

        # 3. Status / Verdict
        status = row.get("status") or row.get("verification_verdict")
        if status:
            status_clean = str(status).strip().upper()
            status_counts[status_clean] = status_counts.get(status_clean, 0) + 1
            if status_clean not in VALID_STATUSES:
                errors.append(f"Row {idx}: Invalid status '{status}' for '{name}'")
        else:
            errors.append(f"Row {idx}: Missing status/verdict for '{name}'")

        # 4. URLs
        for url_field in ["portal_url", "source_url", "lms_portal_url", "evidence_source_url"]:
            url = row.get(url_field)
            if url and str(url).strip():
                clean_url = str(url).strip().upper()
                if clean_url not in ALLOWED_SENTINEL_URLS and not str(url).startswith(("http://", "https://")):
                    errors.append(f"Row {idx}: Invalid URL format in '{url_field}': '{url}'")

    print("\n[*] Breakdown by Verification Status:")
    for st, count in status_counts.items():
        print(f"    - {st}: {count}")

    if errors:
        print(f"\n[x] Validation finished with {len(errors)} error(s):")
        for err in errors[:10]:
            print(f"    - {err}")
        return False
    else:
        print(f"\n[✓] Dataset valid! All {len(records)} records conform to schema and integrity rules.")
        return True

if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "nebula1_verification_dataset.json"
    success = validate_dataset(target)
    sys.exit(0 if success else 1)

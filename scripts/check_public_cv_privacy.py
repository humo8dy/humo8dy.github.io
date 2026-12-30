#!/usr/bin/env python3
"""Report privacy indicators in the public CV without printing any personal values."""
from __future__ import annotations

import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PDF = ROOT / "assets" / "Hussain_Mohamed_CV.pdf"

PATTERNS = {
    "street address / address details": re.compile(
        r"\\b(?:street|st\\.?|road|rd\\.?|avenue|ave\\.?|building|bldg\\.?|apartment|apt\\.?|flat|floor|postal code|zip code)\\b|\\baddress\\s*:",
        re.IGNORECASE,
    ),
    "date of birth": re.compile(r"\\b(?:date of birth|birth date|dob|born on)\\b", re.IGNORECASE),
    "marital status": re.compile(r"\\b(?:marital status|married|unmarried|divorced|widowed)\\b", re.IGNORECASE),
    "military status": re.compile(
        r"\\b(?:military status|military service|military exemption|conscription|exempted from military|completed military)\\b",
        re.IGNORECASE,
    ),
}
PHONE_LABEL = re.compile(r"\\b(?:phone|mobile|telephone|tel\\.?|whatsapp|contact number)\\b", re.IGNORECASE)
PHONE_VALUE = re.compile(r"(?<![A-Za-z])(?:\\+?\\d[\\d\\s()./-]{7,}\\d)(?![A-Za-z])")
EGYPT_MOBILE = re.compile(r"\\b01[0125](?:[\\s-]?\\d){8}\\b")


def main() -> int:
    if not PDF.is_file():
        print("CV privacy scan: public PDF asset not found.")
        return 1
    executable = shutil.which("pdftotext")
    if not executable:
        print("CV privacy scan: pdftotext is unavailable; no content was inspected.")
        return 1
    result = subprocess.run(
        [executable, "-layout", str(PDF), "-"],
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if result.returncode:
        print("CV privacy scan: PDF text extraction failed; no privacy conclusion is available.")
        return 1

    pages = result.stdout.split("\\f")
    findings: list[tuple[int, str]] = []
    for page_number, page in enumerate(pages, start=1):
        if not page.strip():
            continue
        for label, pattern in PATTERNS.items():
            if pattern.search(page):
                findings.append((page_number, label))
        for line in page.splitlines():
            if PHONE_LABEL.search(line) and (PHONE_VALUE.search(line) or EGYPT_MOBILE.search(line)):
                findings.append((page_number, "phone number"))
                break

    if findings:
        for page_number, label in sorted(set(findings)):
            print(f"CV privacy review required: possible {label} on page {page_number}.")
        print("No matched text or personal values were printed. Review the source PDF before redistribution.")
    else:
        print("No targeted phone, street-address, date-of-birth, marital-status, or military-status markers were detected.")
        print("This keyword scan is not proof that the PDF contains no personal data; visually review each page.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

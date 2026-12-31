#!/usr/bin/env python3
"""Scan the public CV text and PDF metadata for specified private-data field types."""
from __future__ import annotations

import re
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PDF = ROOT / "assets" / "Hussain_Mohamed_CV.pdf"

PATTERNS = {
    "street address / address details": re.compile(
        r"\b(?:street\s+address|residential\s+address|home\s+address|postal\s+code|zip\s+code)\b|"
        r"\baddress\s*:|"
        r"\b\d{1,5}\s+[\w.'-]+(?:\s+[\w.'-]+){0,4}\s+"
        r"(?:street|st\.?|road|rd\.?|avenue|ave\.?|lane|ln\.?|drive|dr\.?|boulevard|blvd\.?)\b|"
        r"\b(?:building|bldg\.?)\s*(?:no\.?|#)?\s*\d+\b",
        re.IGNORECASE,
    ),
    "date of birth": re.compile(r"\b(?:date of birth|birth date|dob|born on)\b", re.IGNORECASE),
    "marital / social status": re.compile(
        r"\b(?:marital status|social status|married|unmarried|divorced|widowed|separated)\b|"
        r"\b(?:status\s*:\s*)(?:single|engaged)\b",
        re.IGNORECASE,
    ),
    "military status": re.compile(
        r"\b(?:military status|military service|military exemption|conscription status|"
        r"conscription|exempted from military|completed military)\b",
        re.IGNORECASE,
    ),
}
PHONE_LABEL = re.compile(
    r"\b(?:phone|mobile|telephone|tel\.?|whatsapp|contact number)"
    r"(?:\s+(?:number|no\.?))?\s*[:#]",
    re.IGNORECASE,
)
PHONE_VALUE = re.compile(
    r"(?<![A-Za-z])(?:\+?\d[\d\s()./-]{7,}\d)(?![A-Za-z])"
)
EGYPT_MOBILE = re.compile(r"\b01[0125](?:[\s-]?\d){8}\b")


def run_text_command(arguments: list[str]) -> str:
    result = subprocess.run(
        arguments,
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if result.returncode:
        raise RuntimeError("A required PDF inspection command failed.")
    return result.stdout


def main() -> int:
    if not PDF.is_file():
        print("CV privacy scan: public PDF asset not found.")
        return 1

    pdftotext = shutil.which("pdftotext")
    pdfinfo = shutil.which("pdfinfo")
    if not pdftotext or not pdfinfo:
        print("CV privacy scan: pdftotext/pdfinfo unavailable; text or metadata was not inspected.")
        return 1

    try:
        document_text = run_text_command([pdftotext, "-layout", str(PDF), "-"])
        info_text = run_text_command([pdfinfo, str(PDF)])
        xmp_text = run_text_command([pdfinfo, "-meta", str(PDF)])
    except RuntimeError:
        print("CV privacy scan: PDF text or metadata inspection failed.")
        return 1

    all_text = document_text + "\n" + info_text + "\n" + xmp_text
    pages = document_text.split("\f")
    findings: set[tuple[str, str]] = set()

    for page_number, page in enumerate(pages, start=1):
        if not page.strip():
            continue
        for label, pattern in PATTERNS.items():
            if pattern.search(page):
                findings.add((f"page {page_number}", label))
        if EGYPT_MOBILE.search(page):
            findings.add((f"page {page_number}", "phone number"))
        else:
            for line in page.splitlines():
                if PHONE_LABEL.search(line) and PHONE_VALUE.search(line):
                    findings.add((f"page {page_number}", "phone number"))
                    break

    metadata = info_text + "\n" + xmp_text
    for label, pattern in PATTERNS.items():
        if pattern.search(metadata):
            findings.add(("PDF metadata", label))
    for line in metadata.splitlines():
        if PHONE_LABEL.search(line) and PHONE_VALUE.search(line):
            findings.add(("PDF metadata", "phone number"))
            break

    # Require the public-facing facts approved for this specific two-page CV.
    required = {
        "public location-only header": "6th of October, Giza, Egypt",
        "career transition dates": "Career Transition & Professional Development",
        "SCCP release": "v1.0.2",
        "documented check count": "477 documented checks",
        "CyberTalents count": "28 CyberTalents",
        "Root-Me count": "3 Root-Me",
        "internship overlap note": "Ran Mar–Jun 2022, alongside the start of the Huawei core role.",
    }
    missing = [label for label, value in required.items() if value not in document_text]
    if not re.search(r"Career Transition\s*&\s*Professional Development\s+Oct 2024\s*[–-]\s*Mar 2025", document_text):
        missing.append("career transition date range")
    if not re.search(r"31 documented technical write-ups", document_text):
        missing.append("31 CTF write-ups")
    if not re.search(r"legacy C08 outage", document_text, re.IGNORECASE):
        missing.append("Huawei C08 achievement")
    if not re.search(r"Pages:\s*2\b", info_text):
        missing.append("two-page PDF structure")

    # Do not leave an older private CV copied to a second public PDF path.
    public_pdfs = sorted(
        path.relative_to(ROOT).as_posix()
        for path in ROOT.rglob("*.pdf")
        if ".git" not in path.parts
    )
    if public_pdfs != ["assets/Hussain_Mohamed_CV.pdf"]:
        print("CV privacy scan: unexpected public PDF paths were found.")
        for path in public_pdfs:
            print(f"- {path}")
        return 1

    if findings:
        for location, label in sorted(findings):
            print(f"CV privacy review required: possible {label} in {location}.")
        print("No matched text or personal values were printed.")
    if missing:
        for label in missing:
            print(f"CV content check failed: missing approved {label}.")
    if findings or missing:
        return 1

    print("CV privacy scan passed: targeted private field types were not detected in text or PDF metadata.")
    print("Approved public content, the two-page structure, and the single public PDF asset path were verified.")
    print("This keyword scan is not proof that a PDF contains no personal data; the rendered pages must also be reviewed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

/* Portfolio content is intentionally separate from layout and interaction code. */
window.PORTFOLIO_DATA = {
  focus: {
    core: {
      label: "[01] PRIMARY DOMAIN",
      title: "CS / IMS Voice Core",
      body: "Multi-vendor Voice Core engineering across node integration, Tier-2/3 operations, end-to-end VoLTE and CS voice troubleshooting, deep signaling analysis and KPI optimization.",
      tags: ["CS / IMS", "VoLTE / eSRVCC", "SIP / Diameter", "Multi-Vendor"]
    },
    security: {
      label: "[02] SECURITY RESEARCH",
      title: "Cybersecurity & CTF Research",
      body: "Hands-on offensive security and reverse engineering practice across CyberTalents and Root-Me, including Malware Reverse Engineering, Web Exploitation, Digital Forensics, network analysis and steganography.",
      tags: ["CyberTalents", "Root-Me", "Network Analysis", "Steganography"]
    },
    systems: {
      label: "[03] BUILD & AUTOMATE",
      title: "Systems, Linux & Automation",
      body: "Building practical utilities and workflows with C++, Python 3 and Linux CLI, focused on automation, protocol and data parsing, and native desktop tooling.",
      tags: ["C++", "Python 3", "Arch Linux", "Automation"]
    }
  },
  projects: [
    {
      id: "sccp-gt-inspector",
      title: "SCCP GT Inspector",
      eyebrow: "OPEN SOURCE / TELECOM TOOLING",
      badge: "v1.0.1 RELEASED",
      type: "CORE NETWORK / TELECOM TOOLING / C++17",
      category: "software-engineering",
      categories: ["software-engineering", "tooling"],
      featured: true,
      featureStats: [
        { value: "C++17", label: "Shared analysis core" },
        { value: "3", label: "Front ends" },
        { value: "335", label: "Release test checks passed" }
      ],
      summary: "A shared-core C++17 toolkit for inspecting SS7/SCCP Global Titles: precise byte/nibble header offsets, framing validation, BCD decoding, longest-prefix routing, and duplicate / ping-pong analysis across Linux and Windows front ends.",
      tags: ["C++17", "SS7 / SCCP", "GTI 1–4 / BCD", "Byte & Nibble Offsets", "MTP3 Framing", "Duplicate / Ping-Pong", "Linux / Win32"],
      detail: "SCCP GT Inspector v1.0.1 is a C++17 toolkit by Hussain Mohamed (humo8dy / ZOSAR) for inspecting, decoding, validating and auditing SCCP Global Title records. The Linux CLI, optional localhost web GUI and native Win32 GUI share the same parsing, analysis, model and report-generation core.",
      architecture: "Hex records → byte or exact nibble header slicing → framing selection and bounds checks (legacy, raw, MTP3-ITU, MTP3-ANSI or auto) → SCCP Address Indicator / GTI 1–4 parsing and BCD digit/parity validation → longest-prefix routing → duplicate and OPC/DPC ping-pong findings → terminal table, JSON, CSV and Markdown reports with Mermaid diagrams.",
      takeaways: [
        "Header handling supports byte and exact nibble offsets. Bounds and framing checks distinguish invalid framing from GT decoding issues; strict mode rejects odd nibble offsets, while lenient handling preserves exact slicing and reports framing notes separately.",
        "MTP3 routing-label extraction is explicitly partial and inferred, not a full MSU decoder. Version 1.0.1 clarifies zero-offset and short-label behavior, and separates framing issues, framing notes, GT issues and non-fatal warnings.",
        "GTI 1–4 decoding validates BCD filler placement, odd/even parity and digit length, including the 15-digit E.164 boundary. Trailing 0xFF padding is counted and reported rather than mistaken for an internal filler nibble.",
        "Duplicate classification is consistently based on valid records grouped by decoded GT digits. Separate route findings identify repeated OPC/DPC pairs and reverse-route / ping-pong patterns.",
        "Exports include the terminal table, deterministic JSON and CSV, plus Markdown reports with KPI and decoded-record tables and embedded Mermaid flowchart LR and sequenceDiagram blocks.",
        "The downloadable release archives include SHA256SUMS.txt; verify each downloaded archive with sha256sum -c SHA256SUMS.txt before use.",
        "All front ends reuse the shared C++17 core: Linux CLI and interactive menu with make; optional localhost-only web GUI with make gui; and native Windows sccp-gt-win32.exe built with CMake (MSVC or MinGW-w64)."
      ],
      author: "Hussain Mohamed · humo8dy / ZOSAR",
      notice: "Synthetic or sanitized inputs only. Bundled samples are invented test data. The tool does not anonymize or redact subscriber identifiers, production Global Titles, signaling captures or operator routing data; sanitize inputs before use or sharing.",
      link: "https://github.com/humo8dy/sccp-gt-inspector/tree/main",
      linkLabel: "View v1.0.1 source on GitHub",
      releaseLink: "https://github.com/humo8dy/sccp-gt-inspector/releases/tag/v1.0.1",
      releaseLinkLabel: "Open v1.0.1 release",
      caseStudyLink: "/case-studies/sccp-gt-inspector/",
      caseStudyLabel: "Read engineering case study",
      symbol: "GT"
    },
    {
      id: "cybertalents-ctf",
      title: "CyberTalents CTF",
      eyebrow: "CYBERTALENTS / CTF RESEARCH",
      badge: "28 DOCUMENTED",
      type: "CTF / SECURITY RESEARCH",
      category: "security-research",
      categories: ["security-research", "cybertalents-ctf"],
      summary: "A focused archive of 28 documented CyberTalents challenge write-ups covering threat hunting, web exploitation, reverse engineering, digital forensics and security investigation.",
      tags: ["CyberTalents", "28 Write-ups", "Threat Hunting", "Web Security", "Reverse Engineering", "Digital Forensics"],
      detail: "A dedicated collection of 28 CyberTalents challenge write-ups, maintained as structured, reproducible notes. Each challenge has its own page in the portfolio knowledge base, preserving its category, source attribution and technical investigation.",
      architecture: "CyberTalents challenges → category-based index → individual challenge write-up, with searchable titles, tags and standalone notes.",
      takeaways: [
        "Browse 28 documented CyberTalents challenges without mixing them with other platforms.",
        "Explore threat hunting, web security, reverse engineering and digital forensics notes.",
        "Open each challenge as a standalone write-up with its original source reference."
      ],
      link: "/ctfs/?platform=CyberTalents",
      linkLabel: "Browse CyberTalents CTF",
      symbol: "CT"
    },
    {
      id: "root-me-ctf",
      title: "Root-Me CTF",
      eyebrow: "ROOT-ME / CTF RESEARCH",
      badge: "3 DOCUMENTED",
      type: "CTF / SECURITY RESEARCH",
      category: "security-research",
      categories: ["security-research", "rootme-ctf"],
      summary: "A separate collection of 3 documented Root-Me challenge write-ups, focused on practical security exercises and reproducible technical notes.",
      tags: ["Root-Me", "3 Write-ups", "Network Security", "Challenge Research"],
      detail: "A dedicated Root-Me collection containing three documented challenge write-ups. These notes remain distinct from the CyberTalents archive while sharing the same searchable knowledge-base experience.",
      architecture: "Root-Me challenges → platform-specific index → individual challenge write-up, with searchable titles, categories and tags.",
      takeaways: [
        "Browse the three Root-Me write-ups independently.",
        "Keep Root-Me research separate from CyberTalents challenge notes.",
        "Open each challenge as a standalone page with its original source reference."
      ],
      link: "/ctfs/?platform=Root-Me",
      linkLabel: "Browse Root-Me CTF",
      symbol: "RM"
    },
    {
      id: "source-decoder",
      title: "XML Source Decoder",
      eyebrow: "TOOLING / C++",
      type: "C++",
      category: "software-engineering",
      categories: ["software-engineering", "tooling"],
      summary: "A C++ helper maintained alongside the Book Lover challenge material to decode the extracted source representation.",
      tags: ["C++", "Utility", "Source Analysis", "CTF Tooling"],
      detail: "The CTF repository includes decode_source.cpp and a Python counterpart. This portfolio card links directly to the C++ implementation rather than presenting it as a standalone product.",
      architecture: "Challenge output / encoded source → local C++ decoding helper → readable source for subsequent analysis.",
      link: "https://github.com/humo8dy/CTF/blob/main/Cybertalents/Web/Book%20Lover/decode_source.cpp",
      linkLabel: "View C++ source",
      symbol: "C++"
    }
  ]
};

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
      category: "core",
      categories: ["core", "tooling"],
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
      id: "core-voice",
      title: "CS / IMS Voice Core",
      eyebrow: "PROFESSIONAL FOCUS",
      type: "CORE",
      category: "core",
      summary: "End-to-end expertise across Circuit-Switched and IMS voice architectures—spanning node integration, Tier-2/3 operations, deep signaling analysis, and KPI optimization on multi-vendor networks.",
      tags: ["P/I/S-CSCF", "MTAS", "MSS / MGW", "SIP", "Diameter", "SS7 / ISUP", "BICC"],
      detail: "Core engineering across Circuit-Switched and IMS domains, combining node integration, Tier-2/Tier-3 operations, end-to-end service troubleshooting, signaling analysis and KPI optimization in multi-vendor operator networks.",
      architecture: "Voice service and media behavior → SIP / ISUP / BICC / MAP signaling traces → CSCF, MTAS, MSS and media-gateway analysis → KPI correlation, root-cause isolation and service validation.",
      takeaways: [
        "Trace end-to-end voice sessions across control-plane and media-plane nodes.",
        "Correlate signaling evidence with service KPIs to isolate faults and degradation.",
        "Support integration, operational recovery and validated network changes across multi-vendor core environments."
      ],
      link: "#experience",
      linkLabel: "Explore experience",
      symbol: "⌁"
    },
    {
      id: "orange-egypt-core",
      title: "Orange Egypt — CS/IMS Core Integration",
      eyebrow: "PROFESSIONAL FOCUS",
      badge: "Tier-1 Integration",
      type: "ORANGE EGYPT / CORE INTEGRATION",
      category: "core",
      summary: "Delivered multi-node CS/IMS core integration, parameter design, software upgrades, and Acceptance Test Procedures (ATP) in a high-traffic Tier-1 operator environment.",
      tags: ["CS / IMS", "ATP", "MSOFTX3000", "UMG8900", "ATS / CSCF", "SIP / Diameter"],
      detail: "Core integration delivery for Orange Egypt, covering multi-node CS/IMS implementation, parameter design, software upgrades, acceptance procedures and end-to-end service verification in a Tier-1 operator environment.",
      architecture: "Solution and parameter design → node readiness and CS/IMS integration → software upgrade execution → SIP / Diameter and call-flow validation → ATP evidence and delivery handover.",
      takeaways: [
        "Integrate multi-node CS/IMS solutions against operator design and parameter requirements.",
        "Coordinate software upgrades and verify service behavior after implementation.",
        "Complete ATP with documented signaling and end-to-end call-flow evidence."
      ],
      link: "#experience",
      linkLabel: "Explore experience",
      symbol: "OE"
    },
    {
      id: "tunisie-telecom-core",
      title: "Tunisie Telecom (TT) — Cross-Border Integration",
      eyebrow: "PROFESSIONAL FOCUS",
      badge: "Regional Delivery",
      type: "TUNISIE TELECOM / CORE INTEGRATION",
      category: "core",
      summary: "Executed cross-border Core CS/IMS node integration, live call-flow verification, and interworking troubleshooting (roaming, handover, release cause mapping) for a major North African operator.",
      tags: ["Regional Delivery", "CS / IMS", "Call-Flow Verification", "Interworking", "ATP"],
      detail: "Cross-border CS/IMS integration for Tunisie Telecom, spanning node onboarding, live call-flow verification and interworking troubleshooting across roaming, handover and release-cause mapping scenarios.",
      architecture: "Regional node integration → operator and vendor interworking alignment → roaming and handover call-flow validation → release-cause analysis → ATP and cross-market delivery follow-up.",
      takeaways: [
        "Validate end-to-end call flows across regional core nodes and interworking boundaries.",
        "Investigate roaming, handover and release-cause behavior using live signaling traces.",
        "Coordinate integration and acceptance activities across vendor and operator teams."
      ],
      link: "#experience",
      linkLabel: "Explore experience",
      symbol: "TT"
    },
    {
      id: "huawei-etac-foundation",
      title: "Huawei ETAC — Escalation & Deep Trace Analysis",
      eyebrow: "PROFESSIONAL FOCUS",
      badge: "ETAC / TAC",
      type: "HUAWEI / ETAC ENGINEERING",
      category: "core",
      summary: "High-intensity technical engineering in log/trace triage, complex fault isolation, and SR/RFC resolution alongside Huawei TAC/GTAC across regional operator networks.",
      tags: ["ETAC", "Log & Trace Triage", "TAC Escalation", "RCA", "Core Support"],
      detail: "Huawei ETAC engineering focused on structured log and trace triage, complex fault isolation, Service Request and RFC resolution, and technical coordination with Huawei TAC/GTAC across regional operator networks.",
      architecture: "Operator incident and evidence intake → log / trace correlation → fault-domain isolation → SR / RFC analysis and resolution tracking → TAC / GTAC coordination and technical closure.",
      takeaways: [
        "Correlate node logs, protocol traces and incident symptoms to isolate complex faults.",
        "Drive SR / RFC investigation with structured technical evidence and reproducible findings.",
        "Coordinate escalations with TAC / GTAC and regional operator engineering teams."
      ],
      link: "#experience",
      linkLabel: "Explore experience",
      symbol: "ET"
    },
    {
      id: "telecom-egypt-integration",
      title: "Telecom Egypt — CS/IMS Delivery & Expansion",
      eyebrow: "PROFESSIONAL FOCUS",
      badge: "Core Delivery",
      type: "TELECOM EGYPT / CORE NETWORK",
      category: "core",
      summary: "Supported Core CS/IMS hardware delivery, license/capacity expansions, and acceptance testing for Telecom Egypt core network infrastructure.",
      tags: ["Telecom Egypt", "Core Delivery", "Hardware & Capacity", "ATP", "CS / IMS"],
      detail: "CS/IMS core delivery for Telecom Egypt, covering hardware deployment coordination, license and capacity expansion activities, acceptance testing and service validation across core network infrastructure.",
      architecture: "Hardware and license readiness → core capacity expansion → CS/IMS configuration and service checks → acceptance testing → delivery validation and handover.",
      takeaways: [
        "Coordinate core hardware delivery and capacity-readiness activities.",
        "Support license and capacity expansions across CS/IMS infrastructure.",
        "Validate delivery outcomes through ATP and service-level checks."
      ],
      link: "#experience",
      linkLabel: "Explore experience",
      symbol: "TE"
    },
    {
      id: "ericsson-voice-core-operations",
      title: "Ericsson — Voice Core Back Office & NFVi Operations",
      eyebrow: "PROFESSIONAL FOCUS",
      badge: "Current · BO / IMS",
      type: "ERICSSON / VOICE CORE OPERATIONS",
      category: "core",
      summary: "Current role leading Tier-2/Tier-3 Voice Core & IMS operations, live VoLTE/eSRVCC troubleshooting, ENIQ/EPM KPI optimization, and zero-downtime maintenance on NFVi/Cloud platforms.",
      tags: ["Ericsson", "Back Office", "VoLTE / eSRVCC", "ENIQ / EPM", "NFVi / Cloud"],
      detail: "Current Ericsson Back Office engineering across Voice Core and IMS operations, including Tier-2/Tier-3 troubleshooting, root-cause analysis, live VoLTE and eSRVCC service investigations, KPI optimization and maintenance of virtualized core platforms.",
      architecture: "Incident and KPI monitoring → VoLTE / eSRVCC signaling and media-flow analysis → Voice Core / IMS node RCA → corrective action and service validation → planned NFVi / Cloud maintenance.",
      takeaways: [
        "Lead Tier-2/Tier-3 incident investigation and root-cause analysis across Voice Core and IMS.",
        "Correlate live service traces with ENIQ / EPM performance indicators.",
        "Execute controlled maintenance and upgrades across NFVi / Cloud-based core platforms."
      ],
      link: "#experience",
      linkLabel: "Explore experience",
      symbol: "BO"
    },
    {
      id: "cybertalents-ctf",
      title: "CyberTalents CTF",
      eyebrow: "CYBERTALENTS / CTF RESEARCH",
      badge: "28 DOCUMENTED",
      type: "CTF / SECURITY RESEARCH",
      category: "ctf-security",
      categories: ["ctf-security", "cybertalents-ctf"],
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
      category: "ctf-security",
      categories: ["ctf-security", "rootme-ctf"],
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
      category: "tooling",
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

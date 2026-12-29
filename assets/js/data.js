/* Portfolio content is intentionally separate from layout and interaction code. */
window.PORTFOLIO_DATA = {
  focus: {
    core: {
      label: "[01] PRIMARY DOMAIN",
      title: "CS / IMS Voice Core",
      body: "Engineering toward Solution Architecture through end-to-end CS Core, IMS and PS design, multi-vendor integration, change governance and service assurance across Ericsson and Huawei.",
      tags: ["CS Core / IMS / PS", "VoLTE / VoNR", "5G NSA / SA", "Ericsson × Huawei"]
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
      badge: "v1.0.2 RELEASED",
      type: "CORE NETWORK / TELECOM TOOLING / C++17",
      category: "software-engineering",
      categories: ["software-engineering", "tooling"],
      featured: true,
      featureStats: [
        { value: "C++17", label: "Shared analysis core" },
        { value: "3", label: "Front ends" },
        { value: "477", label: "Checks: 289 core / 85 model / 103 GUI" }
      ],
      summary: "A shared-core C++17 offline auditor for sanitized SCCP GT hex records: BCD decoding, inferred MTP3 framing, expected DPC/SSN CSV audit, opt-in output masking, and heuristic duplicate / reverse OPC-DPC findings across Linux and Windows.",
      tags: ["C++17", "SS7 / SCCP", "GTI 1–4 / BCD", "Byte & Nibble Offsets", "MTP3 Framing", "Heuristic Route-Pair Findings", "Linux / Win32"],
      detail: "SCCP GT Inspector v1.0.2 is an offline C++17 auditor for sanitized textual hexadecimal SCCP GT records. The Linux CLI, optional localhost web GUI and native Win32 GUI share the same parsing, analysis, model and report-generation core.",
      architecture: "Hex records → byte or exact nibble header slicing → framing selection and bounds checks (legacy, raw, MTP3-ITU, MTP3-ANSI or auto) → SCCP Address Indicator / GTI 1–4 parsing and BCD digit/parity validation → longest-prefix routing → duplicate and heuristic repeated/reverse OPC-DPC pair findings → terminal table, JSON, CSV and Markdown reports with Mermaid diagrams.",
      takeaways: [
        "Header handling supports byte and exact nibble offsets. Bounds and framing checks distinguish invalid framing from GT decoding issues; strict mode rejects odd nibble offsets, while lenient handling preserves exact slicing and reports framing notes separately.",
        "MTP3 routing-label extraction is explicitly partial and inferred, not a full MSU decoder. Version 1.0.1 clarifies zero-offset and short-label behavior, and separates framing issues, framing notes, GT issues and non-fatal warnings.",
        "GTI 1–4 decoding validates BCD filler placement, odd/even parity and digit length, including the 15-digit E.164 boundary. Trailing 0xFF padding is counted and reported rather than mistaken for an internal filler nibble.",
        "Duplicate classification is based on valid records grouped by decoded GT digits. Repeated and reverse OPC/DPC pair findings are heuristics, not proof of multi-hop signalling loops.",
        "The expected-route CSV audit compares observed DPC/SSN values with the longest-prefix matching expected row; it is not live-network sign-off.",
        "Opt-in --mask-identifiers and GUI toggles mask supported GT output. Masking keeps the first three and last two digits for GTs longer than five digits and fully masks GTs of five digits or fewer. It remains off by default and is not source anonymization.",
        "The parser accepts sanitized textual hexadecimal records only; it does not read PCAP/PCAPNG or decapsulate M3UA/SCTP/SIGTRAN. MTP3 label extraction remains partial/inferred.",
        "Exports include the terminal table, deterministic JSON and CSV, plus Markdown reports with KPI and decoded-record tables and embedded Mermaid flowchart LR and sequenceDiagram blocks.",
        "The downloadable release archives include SHA256SUMS.txt; verify each downloaded archive with sha256sum -c SHA256SUMS.txt before use.",
        "All front ends reuse the shared C++17 core: Linux CLI and interactive menu with make; optional localhost-only web GUI with make gui; and native Windows sccp-gt-win32.exe built with CMake (MSVC or MinGW-w64)."
      ],
      author: "Implementation commit: shubh2294 · Repository and release: humo8dy",
      notice: "Synthetic inputs only. Masking is off by default and applies only to supported decoded-GT output; OPC/DPC, SSN, metadata and short prefixes remain visible. It does not anonymize source files or make real subscriber reports safe to publish. Sanitize or replace source data before sharing.",
      link: "https://github.com/humo8dy/sccp-gt-inspector/tree/v1.0.2",
      linkLabel: "View v1.0.2 source on GitHub",
      releaseLink: "https://github.com/humo8dy/sccp-gt-inspector/releases/tag/v1.0.2",
      releaseLinkLabel: "Open v1.0.2 release",
      caseStudyLink: "/case-studies/sccp-gt-inspector/",
      caseStudyLabel: "Read engineering case study",
      symbol: "GT"
    },
    {
      id: "ericsson-voice-core",
      title: "Ericsson — Voice Core Operations",
      eyebrow: "ERICSSON / OPERATIONS & SUPPORT",
      badge: "CURRENT ROLE",
      type: "VOICE CORE / CS & IMS",
      category: "telecom-delivery",
      categories: ["telecom-delivery"],
      summary: "Tier-2 / Tier-3 Voice Core and IMS operations, incident investigation, root-cause analysis and service assurance across a Tier-1 operator environment.",
      tags: ["CS / IMS", "Tier-2 / Tier-3", "VoLTE / VoWiFi", "eSRVCC / CSFB", "ENIQ / EPM", "NFVi / Cloud"],
      detail: "Current Ericsson Back Office Voice Core work focused on CS / IMS service operations, complex incident handling and service assurance across a Tier-1 operator environment. The scope includes node-level investigation, end-to-end voice service analysis, KPI review and planned maintenance support.",
      architecture: "Service incident → initial triage → Voice Core / IMS node investigation → signaling and media-flow correlation → root-cause analysis → service recovery and follow-up.",
      takeaways: [
        "Investigate P / I / S-CSCF, MTAS, SBG, BGW, MGCF, MSS and MGW behavior.",
        "Analyze end-to-end VoLTE, VoWiFi, eSRVCC and CSFB signaling and media flows.",
        "Support KPI optimization through ENIQ / EPM and maintenance on NFVi / Cloud-based core platforms."
      ],
      author: "Professional engagement / Ericsson",
      link: "/experience/",
      linkLabel: "View role context",
      symbol: "ER"
    },
    {
      id: "tunisie-telecom-cs-ims-support",
      title: "Tunisie Telecom — CS / IMS Support",
      eyebrow: "OPERATOR SUPPORT / VOICE CORE",
      type: "CS / IMS / CUSTOMER SUPPORT",
      category: "telecom-delivery",
      categories: ["telecom-delivery"],
      summary: "CS / IMS customer support focused on voice services, service issues and technical follow-up in the Tunisian operator environment.",
      tags: ["CS / IMS", "Voice Services", "Customer Support", "Issue Follow-up"],
      detail: "Operator-side Customer Support Engineer scope for Tunisie Telecom, focused on CS / IMS voice services, service issue triage and technical follow-up across the voice core.",
      architecture: "Customer issue → service triage → CS / IMS investigation → technical follow-up and coordination.",
      takeaways: [
        "CS / IMS voice-service customer support.",
        "Service issue triage and technical follow-up.",
        "Detailed delivery and support cases will be added as they are documented."
      ],
      author: "Operator engagement / Tunisie Telecom",
      link: "/experience/",
      linkLabel: "View role context",
      symbol: "TT"
    },
    {
      id: "orange-egypt-cs-ims",
      title: "Orange Egypt — CS / IMS Integration",
      eyebrow: "HUAWEI / CORE INTEGRATION",
      type: "OPERATOR DELIVERY / EGYPT",
      category: "telecom-delivery",
      categories: ["telecom-delivery"],
      summary: "Multi-node CS / IMS integration, parameter design, software upgrades and Acceptance Test Procedures across the operator core environment.",
      tags: ["CS / IMS", "ATP", "MSOFTX3000", "UMG8900", "ATS / CSCF", "SIP / Diameter"],
      detail: "Huawei delivery engagement supporting Orange Egypt core-network integration. The recorded scope includes multi-node CS / IMS integration, parameter design, software upgrades and Acceptance Test Procedures.",
      architecture: "Delivery planning → node and parameter preparation → integration and software activities → ATP → service validation and handover.",
      takeaways: [
        "Multi-node CS / IMS integration and parameter design.",
        "Software upgrades and Acceptance Test Procedures.",
        "Work across MSOFTX3000, UMG8900, ATS / CSCF and SIP / Diameter contexts."
      ],
      author: "Delivery engagement / Huawei",
      link: "/experience/",
      linkLabel: "View Huawei experience",
      symbol: "OE"
    },
    {
      id: "telecom-egypt-cs-ims",
      title: "Telecom Egypt — Core Delivery",
      eyebrow: "HUAWEI / CORE DELIVERY",
      type: "OPERATOR DELIVERY / EGYPT",
      category: "telecom-delivery",
      categories: ["telecom-delivery"],
      summary: "Core CS / IMS hardware delivery, license and capacity expansions, acceptance testing and service validation.",
      tags: ["CS / IMS", "Capacity Expansion", "Hardware", "Licensing", "ATP"],
      detail: "Huawei core-delivery engagement for Telecom Egypt. The recorded scope includes hardware delivery, license and capacity expansion, acceptance testing and service validation.",
      architecture: "Hardware and license readiness → capacity expansion → acceptance testing → service validation and delivery closure.",
      takeaways: [
        "Core CS / IMS hardware delivery.",
        "License and capacity expansion activities.",
        "Acceptance testing and service validation."
      ],
      author: "Delivery engagement / Huawei",
      link: "/experience/",
      linkLabel: "View Huawei experience",
      symbol: "TE"
    },
    {
      id: "tunisie-telecom-cs-ims",
      title: "Tunisie Telecom — Regional Integration",
      eyebrow: "HUAWEI / REGIONAL INTEGRATION",
      type: "OPERATOR DELIVERY / TUNISIA",
      category: "telecom-delivery",
      categories: ["telecom-delivery"],
      summary: "Cross-border CS / IMS node integration, live call-flow verification, roaming and handover interworking troubleshooting.",
      tags: ["CS / IMS", "Regional Integration", "Roaming", "Interworking", "Call Flows"],
      detail: "Huawei regional integration engagement for Tunisie Telecom. The recorded scope includes CS / IMS node integration, live call-flow verification, roaming and handover interworking troubleshooting.",
      architecture: "Regional node integration → service and call-flow verification → roaming / handover interworking checks → troubleshooting and validation.",
      takeaways: [
        "Cross-border CS / IMS node integration.",
        "Live call-flow verification.",
        "Roaming and handover interworking troubleshooting."
      ],
      author: "Regional delivery engagement / Huawei",
      link: "/experience/",
      linkLabel: "View Huawei experience",
      symbol: "TT"
    },
    {
      id: "huawei-etac-tac-support",
      title: "Huawei ETAC / TAC — Technical Escalation",
      eyebrow: "HUAWEI / TECHNICAL SUPPORT",
      type: "TECHNICAL SUPPORT / ESCALATION",
      category: "telecom-delivery",
      categories: ["telecom-delivery"],
      summary: "Log and trace triage, complex fault isolation, SR / RFC resolution and technical escalation coordination.",
      tags: ["ETAC / TAC", "RCA", "Trace Analysis", "SR / RFC", "GTAC"],
      detail: "Huawei technical-support engagement connected to the regional CS / IMS delivery and support scope. Recorded activities include log and trace triage, complex fault isolation, SR / RFC resolution and technical escalation coordination.",
      architecture: "Fault report → log / trace triage → fault isolation → SR / RFC handling → technical escalation and resolution follow-up.",
      takeaways: [
        "Log and trace triage for complex core-network issues.",
        "Fault isolation and root-cause investigation.",
        "SR / RFC resolution and TAC / GTAC escalation coordination."
      ],
      author: "Technical support engagement / Huawei",
      link: "/experience/",
      linkLabel: "View Huawei experience",
      symbol: "TAC"
    },
    {
      id: "cybertalents-ctf",
      title: "CyberTalents CTF",
      eyebrow: "CYBERTALENTS / CTF RESEARCH",
      badge: "28 DOCUMENTED",
      type: "CTF / PLATFORM WRITE-UPS",
      category: "ctfs",
      categories: ["ctfs", "cybertalents-ctf"],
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
      type: "CTF / PLATFORM WRITE-UPS",
      category: "ctfs",
      categories: ["ctfs", "rootme-ctf"],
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

/* Portfolio content is intentionally separate from layout and interaction code. */
window.PORTFOLIO_DATA = {
  focus: {
    core: {
      label: "[01] PRIMARY DOMAIN",
      title: "CS & IMS Voice Core",
      body: "Multi-vendor mobile core delivery and operations: voice service troubleshooting, node-level work, signaling, call-flow analysis and performance monitoring.",
      tags: ["CS / IMS", "MAP / TCAP", "SIP / CAMEL", "Diameter", "ISUP / BICC"]
    },
    security: {
      label: "[02] HANDS-ON PRACTICE",
      title: "CTF & Security Research",
      body: "Structured challenge work across web exploitation, binary exploitation, malware reverse engineering and digital forensics — documented as reproducible write-ups.",
      tags: ["Web Security", "Binary Exploitation", "Malware RE", "Forensics", "Threat Hunting"]
    },
    systems: {
      label: "[03] BUILD & AUTOMATE",
      title: "Systems / Tooling",
      body: "Practical work with C++, Python and Linux command-line environments, including small helpers that make investigation and analysis more repeatable.",
      tags: ["C++", "Python 3", "Linux CLI", "Wireshark", "VMware / NFVi"]
    }
  },
  projects: [
    {
      id: "core-voice",
      title: "CS / IMS Voice Core",
      eyebrow: "PROFESSIONAL FOCUS",
      type: "CORE",
      category: "core",
      summary: "A systems-level focus on circuit-switched and IMS voice services, from node operations and integration to signaling analysis and service troubleshooting.",
      tags: ["CS", "IMS", "MAP / TCAP", "SIP", "CAMEL", "Diameter", "ISUP / BICC"],
      detail: "Professional domain, not a customer-specific project. Work described in the CV includes multi-vendor voice core environments, node operations, Tier-2/Tier-3 troubleshooting, end-to-end call-flow analysis, KPI monitoring, parameter optimization and capacity planning.",
      architecture: "Service behavior → signaling / media traces → core node analysis → KPI and incident follow-up. Protocol coverage includes MAP, TCAP, SIP, CAMEL, Diameter, ISUP and BICC.",
      takeaways: [
        "Connect service symptoms to signaling evidence and the responsible core-network nodes.",
        "Use operational KPIs alongside traces to understand service health.",
        "Follow disciplined troubleshooting, change and validation practices."
      ],
      link: "#experience",
      linkLabel: "Explore experience",
      symbol: "⌁"
    },
    {
      id: "orange-egypt-core",
      title: "Orange Egypt — Core Network Operations & Integration",
      eyebrow: "PROFESSIONAL FOCUS",
      badge: "Carrier Delivery",
      type: "ORANGE EGYPT / CORE OPERATIONS",
      category: "core",
      summary: "Multi-node CS/IMS exposure in a high-traffic Tier-1 operator environment.",
      tags: ["CS / IMS", "MAP", "TCAP", "SIP", "CAMEL", "Diameter", "BICC", "ISUP", "KPI Health"],
      detail: "Carrier delivery and integration exposure in an Orange Egypt Tier-1 operator environment. The work focus spans voice core stability across multiple CS/IMS nodes, signaling analysis, KPI health and disciplined change execution.",
      architecture: "Operational path: service and node health checks → signaling / call-flow analysis across MAP, TCAP, SIP, CAMEL, Diameter, BICC and ISUP → KPI review → controlled change preparation, execution and post-change validation.",
      takeaways: [
        "Understand how signaling behavior, node health and service KPIs connect in a high-traffic operator environment.",
        "Use protocol traces and call-flow evidence to support fault isolation across CS and IMS domains.",
        "Treat change safety and post-change verification as part of service stability."
      ],
      link: "#experience",
      linkLabel: "Explore experience",
      symbol: "OE"
    },
    {
      id: "tunisie-telecom-core",
      title: "Tunisie Telecom (TT) — Cross-Border Core Integration & Operations",
      eyebrow: "PROFESSIONAL FOCUS",
      badge: "Regional Scope",
      type: "TUNISIE TELECOM / REGIONAL OPERATIONS",
      category: "core",
      summary: "International core network integration and operations across approximately 12 integrated core nodes, supporting networks averaging around 30M subscribers.",
      tags: ["Multi-vendor", "CS / IMS", "Call-flow Verification", "Node Integration", "Incident Handling"],
      detail: "Cross-border core integration and operations supporting Tunisie Telecom environments. The scope involved approximately 12 integrated core nodes across networks averaging around 30M subscribers, requiring adaptability to different vendor and operator standards, end-to-end call-flow verification and multi-market incident handling.",
      architecture: "Integration and operations path: align vendor / operator standards → verify node connectivity and interworking → execute end-to-end call-flow checks → investigate incidents across market and service boundaries → confirm service behavior after corrective actions.",
      takeaways: [
        "Adapt integration and troubleshooting methods to different vendor and operator practices.",
        "Verify service behavior end to end rather than treating node configuration as an isolated task.",
        "Coordinate incident analysis across multiple markets and core-network domains."
      ],
      link: "#experience",
      linkLabel: "Explore experience",
      symbol: "TT"
    },
    {
      id: "huawei-etac-telecom-egypt",
      title: "Huawei ETAC & Telecom Egypt Account — Foundational Escalation & Core Exposure",
      eyebrow: "PROFESSIONAL FOCUS",
      badge: "Foundation · ETAC",
      type: "HUAWEI ETAC / TELECOM EGYPT ACCOUNT",
      category: "core",
      summary: "Formative escalation and core network exposure within Huawei ETAC, supporting the Telecom Egypt account.",
      tags: ["ETAC", "Log Triage", "Trace Analysis", "Vendor Escalation", "Core Network"],
      detail: "A high-intensity learning and technical foundation period within Huawei ETAC, supporting the Telecom Egypt account. The experience built disciplined log and trace triage, familiarity with vendor escalation workflows and practical awareness of the operational constraints of a national operator environment. This is presented as foundational exposure, not ownership of production rollouts or architecture leadership.",
      architecture: "Escalation workflow: collect logs and traces → classify symptoms and evidence → perform initial core-network triage → prepare a reproducible technical summary → coordinate escalation through vendor support processes → track findings and operational impact.",
      takeaways: [
        "Build disciplined habits for log collection, trace triage and evidence-based fault descriptions.",
        "Learn how vendor escalation processes work and what information makes an escalation actionable.",
        "Develop real-world familiarity with national-operator constraints while treating this period as a technical foundation."
      ],
      link: "#experience",
      linkLabel: "Explore experience",
      symbol: "ET"
    },
    {
      id: "book-lover",
      title: "Book Lover",
      eyebrow: "CYBERTALENTS / WEB SECURITY",
      type: "WEB",
      category: "ctf-re",
      summary: "Investigated an XML upload workflow, validated how the application handled XML documents and followed the source-review path documented in the challenge write-up.",
      tags: ["Web Security", "XML", "HTTP", "Source Analysis"],
      detail: "The write-up records reconnaissance, multipart upload behavior, valid and malformed XML testing, response comparison and follow-up source analysis. A challenge helper is included separately.",
      architecture: "HTTP reconnaissance → multipart XML upload → parser behavior checks → application/source investigation.",
      link: "https://github.com/humo8dy/CTF/tree/main/Cybertalents/Web/Book%20Lover",
      linkLabel: "Read write-up",
      symbol: "</>"
    },
    {
      id: "one-shot",
      title: "One Shot",
      eyebrow: "CYBERTALENTS / EXPLOITATION",
      type: "PWN",
      category: "ctf-re",
      summary: "32-bit Linux ELF challenge built around an uncontrolled format string and carefully planned 16-bit writes using %hn.",
      tags: ["i386", "Format String", "%hn", "Pwntools"],
      detail: "The documented analysis traces the vulnerable printf call, maps the shellcode region, identifies the positional argument offset and validates the write strategy against the local challenge binary before remote interaction.",
      architecture: "Binary inspection → disassembly / GDB → format-string offset → %hn write planning → local validation → authorized CTF target.",
      link: "https://github.com/humo8dy/CTF/tree/main/Cybertalents/Exploitation/One%20shot",
      linkLabel: "Read write-up",
      symbol: "01"
    },
    {
      id: "d00r",
      title: "D00r",
      eyebrow: "CYBERTALENTS / MALWARE RE",
      type: "RE",
      category: "ctf-re",
      summary: "Reverse-engineered a stripped 64-bit ELF sample, locating its validation routine through string references and disassembly.",
      tags: ["ELF64", "radare2", "Static Analysis", "Validation Logic"],
      detail: "The write-up follows archive extraction, file identification, strings analysis, cross-reference navigation and inspection of the input-validation function.",
      architecture: "Sample extraction → file identification → strings → cross-references → disassembly → validation routine analysis.",
      link: "https://github.com/humo8dy/CTF/tree/main/Cybertalents/Malware%20Reverse%20Engineering/D00r",
      linkLabel: "Read write-up",
      symbol: "RE"
    },
    {
      id: "ghosted",
      title: "Ghosted",
      eyebrow: "CYBERTALENTS / THREAT HUNTING",
      type: "DFIR",
      category: "ctf-re",
      summary: "Investigated Windows artifacts, event logs, persistence clues, PowerShell activity and potential data-exfiltration evidence.",
      tags: ["Threat Hunting", "Windows Logs", "PowerShell", "MITRE ATT&CK"],
      detail: "The repository write-up emphasizes evidence correlation, artifact review, MITRE ATT&CK mapping and defensive detection takeaways. Sensitive challenge values are redacted.",
      architecture: "Artifact triage → event-log review → persistence and PowerShell analysis → evidence correlation → ATT&CK mapping.",
      link: "https://github.com/humo8dy/CTF/tree/main/Cybertalents/%20Threat%20Hunting%20/Ghosted",
      linkLabel: "Read write-up",
      symbol: "DF"
    },
    {
      id: "drop",
      title: "Drop",
      eyebrow: "CYBERTALENTS / MACHINES",
      type: "RCE",
      category: "ctf-re",
      summary: "A Drupal 7 machine challenge focused on identifying and validating CVE-2018-7600 in an authorized lab environment.",
      tags: ["Drupal 7", "CVE-2018-7600", "Web", "Python"],
      detail: "The write-up records version fingerprinting, confirmation of Drupal 7.57, analysis of the affected Form API behavior and controlled validation of the challenge exploit path.",
      architecture: "Web fingerprinting → Drupal version confirmation → CVE applicability review → controlled lab validation → evidence notes.",
      link: "https://github.com/humo8dy/CTF/tree/main/Cybertalents/Machines/Drop",
      linkLabel: "Read write-up",
      symbol: "RCE"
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

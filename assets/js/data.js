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
      title: "Penetration Testing & Bug Bounty",
      body: "Hands-on information-security practice focused on penetration testing, bug bounty research, web exploitation and CTF challenges — documented through clear, reproducible write-ups.",
      tags: ["Penetration Testing", "Bug Bounty", "Web Security", "CTF Player", "Threat Hunting"]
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
      title: "Orange Egypt — CS/IMS Core Integration",
      eyebrow: "PROFESSIONAL FOCUS",
      badge: "Integration Delivery",
      type: "ORANGE EGYPT / CORE INTEGRATION",
      category: "core",
      summary: "Multi-node CS/IMS integration exposure in a high-traffic Tier-1 operator environment.",
      tags: ["CS / IMS", "MAP", "TCAP", "SIP", "CAMEL", "Diameter", "BICC", "ISUP", "Acceptance Testing"],
      detail: "Core network integration and delivery exposure in an Orange Egypt Tier-1 operator environment. The scope is framed around multi-node CS/IMS integration, signaling and call-flow verification, hardware delivery and acceptance activities—not ongoing back-office operations.",
      architecture: "Integration path: review solution and node prerequisites → coordinate CS/IMS integration activities → verify signaling and end-to-end call flows across MAP, TCAP, SIP, CAMEL, Diameter, BICC and ISUP → complete acceptance checks and handover evidence.",
      takeaways: [
        "Distinguish integration and acceptance work from steady-state network operations.",
        "Verify signaling and end-to-end service behavior across multiple core nodes.",
        "Use structured acceptance evidence to support delivery handover."
      ],
      link: "#experience",
      linkLabel: "Explore experience",
      symbol: "OE"
    },
    {
      id: "tunisie-telecom-core",
      title: "Tunisie Telecom (TT) — Cross-Border Core Integration",
      eyebrow: "PROFESSIONAL FOCUS",
      badge: "Regional Integration",
      type: "TUNISIE TELECOM / INTEGRATION",
      category: "core",
      summary: "Cross-border core integration across approximately 12 integrated nodes, supporting networks averaging around 30M subscribers.",
      tags: ["Multi-vendor", "CS / IMS", "Call-flow Verification", "Node Integration", "Multi-market"],
      detail: "Cross-border core integration exposure supporting Tunisie Telecom environments. The scope involved approximately 12 integrated core nodes across networks averaging around 30M subscribers, requiring adaptability to different vendor and operator standards, end-to-end call-flow verification and coordination across markets.",
      architecture: "Integration path: align vendor and operator standards → verify node connectivity and interworking → execute end-to-end CS/IMS call-flow checks → document integration results and coordinate cross-market follow-up.",
      takeaways: [
        "Adapt integration methods to different vendor and operator standards.",
        "Verify end-to-end call flows across integrated core nodes.",
        "Coordinate technical follow-up across multiple markets."
      ],
      link: "#experience",
      linkLabel: "Explore experience",
      symbol: "TT"
    },
    {
      id: "huawei-etac-foundation",
      title: "Huawei ETAC — Foundational Escalation & Core Exposure",
      eyebrow: "PROFESSIONAL FOCUS",
      badge: "Foundation · ETAC",
      type: "HUAWEI / ETAC TECHNICAL FOUNDATION",
      category: "core",
      summary: "A high-intensity learning and technical foundation in log/trace triage, vendor escalation and core-network support.",
      tags: ["ETAC", "Log Triage", "Trace Analysis", "Vendor Escalation", "Core Support"],
      detail: "A formative period within Huawei ETAC focused on building disciplined log and trace triage, understanding vendor escalation workflows and developing practical familiarity with operator support constraints. This entry describes a technical foundation and escalation exposure; it does not claim ownership of full production rollouts or architecture leadership.",
      architecture: "Escalation workflow: collect logs and traces → classify symptoms and supporting evidence → perform initial core-network triage → prepare a clear technical summary → coordinate escalation through vendor support processes.",
      takeaways: [
        "Build disciplined habits for log collection, trace triage and evidence-based fault descriptions.",
        "Understand vendor escalation paths and the information needed to make an escalation actionable.",
        "Develop practical awareness of operator constraints without overstating project ownership."
      ],
      link: "#experience",
      linkLabel: "Explore experience",
      symbol: "ET"
    },
    {
      id: "telecom-egypt-integration",
      title: "Telecom Egypt — CS/IMS Core Network Integration",
      eyebrow: "PROFESSIONAL FOCUS",
      badge: "Integration Delivery",
      type: "TELECOM EGYPT / HUAWEI ACCOUNT",
      category: "core",
      summary: "Core CS/IMS integration and acceptance activity delivered through Huawei for the Telecom Egypt account.",
      tags: ["CS / IMS", "Core Integration", "Hardware Delivery", "Acceptance Testing", "Call-flow Verification"],
      detail: "Telecom Egypt is represented here as an operator-account integration project delivered through Huawei, not as a direct employment relationship. The card isolates the Telecom Egypt integration scope from the separate Huawei ETAC foundational escalation experience.",
      architecture: "Account integration scope: Huawei delivery context → CS/IMS core integration activities → hardware and configuration delivery as assigned → end-to-end call-flow verification → acceptance testing and delivery evidence.",
      takeaways: [
        "Keep the operator account distinct from the Huawei ETAC support function.",
        "Frame the work as core network integration and delivery, not steady-state back-office operations.",
        "Use end-to-end verification and acceptance evidence to validate integration outcomes."
      ],
      link: "#experience",
      linkLabel: "Explore experience",
      symbol: "TE"
    },
    {
      id: "etisalat-egypt-back-office",
      title: "Etisalat Egypt — Voice Core Back Office Operations",
      eyebrow: "PROFESSIONAL FOCUS",
      badge: "Operation BO",
      type: "ETISALAT EGYPT / CURRENT POSITION",
      category: "core",
      summary: "Current Back Office Operations (BO) position supporting mobile-core voice services.",
      tags: ["Back Office", "Operations", "Voice Core", "CS / IMS"],
      detail: "Current position at Etisalat Egypt within the Back Office Operations (BO) function. This is an operations role, distinct from the integration and delivery assignments listed separately. The description is intentionally limited to the role and domain provided, without assuming specific node ownership, KPI targets or change-approval authority.",
      architecture: "Operational function: back-office support for mobile-core voice services → operational coordination and follow-up → escalation through the relevant support workflow when required. Specific node names, tools and KPIs can be added when confirmed.",
      takeaways: [
        "This is the current operations-side role, not a network integration project.",
        "The Back Office (BO) function is clearly separated from delivery and acceptance work.",
        "No unconfirmed node ownership, KPI targets or change authority are implied."
      ],
      link: "#experience",
      linkLabel: "Explore experience",
      symbol: "BO"
    },
    {
      id: "cybertalents-platform",
      title: "CyberTalents",
      eyebrow: "CYBERTALENTS / CTF PLATFORM",
      badge: "Platform Archive",
      type: "CTF PLATFORM",
      category: "ctf-security",
      summary: "A central entry point to my CyberTalents security research and write-up archive, organized by category in a dedicated knowledge base.",
      tags: ["Web Security", "Exploitation", "Digital Forensics", "Threat Hunting", "Malware Reverse Engineering", "Machines"],
      detail: "This entry represents the CyberTalents platform collection as a whole. Individual challenge write-ups are intentionally kept out of the portfolio project grid and are organized in the separate CTF Knowledge Base, where every write-up has its own page.",
      architecture: "CTFs → CyberTalents → category → standalone write-up page. The knowledge base provides one searchable place to browse the platform's published work.",
      takeaways: [
        "Keep the portfolio project index focused on platforms and collections rather than individual challenge cards.",
        "Browse the CyberTalents archive from one dedicated entry point.",
        "Open each write-up in the separate CTF Knowledge Base when detailed challenge notes are needed."
      ],
      link: "/ctfs/",
      linkLabel: "Open Knowledge Base",
      symbol: "CT"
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

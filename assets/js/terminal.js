(() => {
  "use strict";
  const root = document.getElementById("interactive-terminal");
  if (!root) return;
  const output = root.querySelector("#terminal-output");
  const form = root.querySelector("#terminal-form");
  const input = root.querySelector("#terminal-input");
  if (!output || !form || !input) return;

  const history = [];
  let historyIndex = 0;
  const escapeHTML = (value) => String(value).replace(/[&<>"']/g, (char) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  })[char]);

  const help = [
    "Available portfolio commands:",
    "  help            Show this command list",
    "  whoami          Profile summary",
    "  skills          Technical focus areas",
    "  projects        Selected public projects",
    "  experience      Professional timeline",
    "  certifications  Academic credentials and training note",
    "  contact         Contact channels",
    "  clear           Clear the terminal",
    "  open sccp       Open the SCCP GT Inspector case study"
  ].join("\n");

  const commands = {
    help: () => help,
    whoami: () => "Hussain Mohamed (humo8dy / ZOSAR)\nCore Network Engineer across Huawei and Ericsson environments, building toward solution architecture through end-to-end CS Core, IMS and PS delivery, operations and service recovery.",
    skills: () => "CORE DOMAINS\n  CS Core · IMS · PS / EPC · VoLTE · VoNR · 5G NSA / SA\n\nPROTOCOLS & SIGNALING\n  SIP · Diameter · MAP / TCAP · SS7 · ISUP · BICC · CAMEL\n\nNODES & PLATFORMS\n  Huawei MSOFTX3000 · UMG8900 · ATS / CSCF\n  Ericsson P / I / S-CSCF · MTAS · SBG · BGW · MGCF · MSS · MGW\n\nOSS & TOOLS\n  ENIQ / EPM · Wireshark · Network Probes · VMware / NFVi · Linux · C++ / Python\n\nDELIVERY & GOVERNANCE\n  Planning · Implementation · RFC / TCR · Patch / Software Upgrades · ATP · KPI / Trace RCA · Recovery\n\nINDEPENDENT SECURITY PRACTICE\n  Freelance Offensive Security · Bug Bounty · Web Exploitation · Reverse Engineering · Digital Forensics",
    projects: () => 'Selected public work:\n  SCCP GT Inspector — <a href="/case-studies/sccp-gt-inspector/">Read engineering case study ↗</a>\n  CyberTalents + Root-Me — <a href="/ctfs/">Browse write-ups ↗</a>\n  Root-Me source — <a href="https://github.com/humo8dy/CTF/tree/main/Root-me" target="_blank" rel="noopener noreferrer">Open Root-Me write-ups ↗</a>\n  GitHub — <a href="https://github.com/humo8dy" target="_blank" rel="noopener noreferrer">github.com/humo8dy ↗</a>',
    experience: () => "PROFESSIONAL TIMELINE\n  Ericsson — BO Voice Core / CS-IMS (Mar 2025 – Present)\n  TCR governance · Tier-2/3 RCA · KPI and signaling traces · Patch / software upgrades\n\n  Huawei — Core Network Delivery & Support (Mar 2022 – Sep 2024)\n  RFC governance · Multi-node integration · ATP · Capacity / software activities\n  Orange Egypt · Telecom Egypt · Tunisie Telecom · Huawei ETAC / TAC\n  High-impact legacy C08 traffic recovery\n\nUse the Experience page for the full role descriptions and lifecycle scope.",
    certifications: () => "The Learning section distinguishes academic credentials, industry training and technical coursework. CEH, OSCP, CCNA and MCSA are listed as curriculum or training topics, not as independently earned certifications.",
    contact: () => 'EMAIL  <a href="mailto:hussainmohamed-eg@hotmail.com">hussainmohamed-eg@hotmail.com</a>\nGITHUB <a href="https://github.com/humo8dy" target="_blank" rel="noopener noreferrer">github.com/humo8dy</a>\nLINKEDIN <a href="https://www.linkedin.com/in/hussain-mohamed-eg" target="_blank" rel="noopener noreferrer">linkedin.com/in/hussain-mohamed-eg</a>',
    ls: () => "about.txt\nskills.txt\nexperience.log\nprojects/\nctfs/\ncontact.txt",
    pwd: () => "~/humo8dy/portfolio"
  };

  const append = (className, html) => {
    const line = document.createElement("div");
    line.className = className;
    line.innerHTML = html;
    output.appendChild(line);
    output.scrollTop = output.scrollHeight;
  };

  const run = (raw) => {
    const command = raw.trim();
    if (!command) return;
    append("terminal-line-command", "<b>$</b>" + escapeHTML(command));
    const parts = command.split(/\s+/);
    const name = parts.shift().toLowerCase();
    if (name === "clear") {
      output.innerHTML = '<p class="terminal-welcome">Terminal cleared. Type <code>help</code> to continue.</p>';
      return;
    }
    if (name === "open" && parts.join(" ").toLowerCase().startsWith("sccp")) {
      append("terminal-line-result", '<a href="/case-studies/sccp-gt-inspector/">Open SCCP GT Inspector engineering case study ↗</a>');
      return;
    }
    if (commands[name]) append("terminal-line-result", commands[name]());
    else append("terminal-line-muted", 'Command not found: ' + escapeHTML(name) + '. Type "help" to see available commands.');
  };

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    const value = input.value.trim();
    if (!value) return;
    history.push(value);
    historyIndex = history.length;
    run(value);
    input.value = "";
  });

  input.addEventListener("keydown", (event) => {
    if (event.key === "ArrowUp") {
      event.preventDefault();
      if (!history.length) return;
      historyIndex = Math.max(0, historyIndex - 1);
      input.value = history[historyIndex] || "";
    } else if (event.key === "ArrowDown") {
      event.preventDefault();
      historyIndex = Math.min(history.length, historyIndex + 1);
      input.value = history[historyIndex] || "";
    } else if (event.key === "Tab") {
      const prefix = input.value.trim().toLowerCase();
      const options = Object.keys(commands).concat(["clear", "open sccp"]);
      const match = options.find((item) => item.startsWith(prefix));
      if (match) {
        event.preventDefault();
        input.value = match;
      }
    } else if (event.ctrlKey && event.key.toLowerCase() === "l") {
      event.preventDefault();
      output.innerHTML = '<p class="terminal-welcome">Terminal cleared. Type <code>help</code> to continue.</p>';
    }
  });

  root.querySelectorAll("[data-terminal-command]").forEach((button) => {
    button.addEventListener("click", () => {
      run(button.dataset.terminalCommand || "");
      input.focus();
    });
  });
})();
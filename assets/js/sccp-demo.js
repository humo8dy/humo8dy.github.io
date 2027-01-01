(function () {
  "use strict";
  var parser = window.SccpBrowserParser;
  var root = document.getElementById("live-demo");
  if (!parser || !root) return;
  var samples = {
    gti4: { label: "Valid — GTI 4 / even BCD (synthetic fixture R1)", hex: "02 48 00 51 12 06 00 12 08 99 09 10 21 32 43" },
    gti1: { label: "Valid — GTI 1 / NAI + BCD (synthetic fixture R4)", hex: "01 84 00 32 06 08 06 99 89 88 77" },
    gti2: { label: "Valid — GTI 2 / translation type (synthetic fixture R3)", hex: "02 08 E8 13 0A 07 05 99 59 55 66 76" },
    gti3: { label: "Valid — GTI 3 / NP + ES (synthetic fixture R12)", hex: "02 08 E8 13 0E 06 00 72 32 54 76 98" },
    broken: { label: "Malformed — truncated GT header (synthetic fixture R10)", hex: "02 48 00 51 12 06 00" }
  };
  var selector = root.querySelector("#sccp-sample");
  var input = root.querySelector("#sccp-hex");
  var mask = root.querySelector("#sccp-mask");
  var status = root.querySelector("#sccp-status");
  var groups = root.querySelector("#sccp-groups");
  var findings = root.querySelector("#sccp-findings");
  var raw = root.querySelector("#sccp-raw");
  var copy = root.querySelector("#sccp-copy");
  var lastResult = null;
  Object.keys(samples).forEach(function (key) {
    var option = document.createElement("option");
    option.value = key;
    option.textContent = samples[key].label;
    selector.appendChild(option);
  });
  function el(tag, text, className) {
    var node = document.createElement(tag);
    if (text !== undefined && text !== null) node.textContent = String(text);
    if (className) node.className = className;
    return node;
  }
  function renderResult(result) {
    groups.replaceChildren();
    var buckets = {};
    result.fields.forEach(function (field) {
      if (field.group === "Validation findings") return;
      (buckets[field.group] || (buckets[field.group] = [])).push(field);
    });
    Object.keys(buckets).forEach(function (name) {
      var section = el("section", null, "sccp-demo-group");
      section.appendChild(el("h3", name));
      var table = el("table", null, "sccp-demo-table");
      var head = document.createElement("thead");
      var heading = document.createElement("tr");
      heading.appendChild(el("th", "Field"));
      heading.appendChild(el("th", "Decoded value"));
      heading.appendChild(el("th", "Byte offset"));
      head.appendChild(heading);
      table.appendChild(head);
      var body = document.createElement("tbody");
      buckets[name].forEach(function (field) {
        var tr = document.createElement("tr");
        tr.appendChild(el("th", field.name));
        tr.appendChild(el("td", parser.displayValue(field, mask.checked)));
        var offset = field.start === null ? "—" : (field.start === field.end ? String(field.start) : field.start + "–" + field.end);
        tr.appendChild(el("td", offset));
        body.appendChild(tr);
      });
      table.appendChild(body);
      section.appendChild(table);
      groups.appendChild(section);
    });
    status.dataset.state = "ok";
    status.textContent = "VALID · " + result.byteLength + " bytes · " + result.gt.digits.length + " GT digits · " + result.framing;
    findings.replaceChildren();
    var allFindings = result.warnings.slice();
    findings.appendChild(el("strong", allFindings.length ? "Validation findings" : "Validation findings: none"));
    if (allFindings.length) {
      var list = document.createElement("ul");
      allFindings.forEach(function (item) { list.appendChild(el("li", item)); });
      findings.appendChild(list);
    }
    raw.textContent = result.normalizedHex.match(/.{1,2}/g).join(" ");
  }
  function inspect() {
    try {
      lastResult = parser.decode(input.value);
      renderResult(lastResult);
      copy.disabled = false;
    } catch (error) {
      lastResult = null;
      groups.replaceChildren();
      findings.replaceChildren();
      raw.textContent = "";
      status.dataset.state = "error";
      status.textContent = "INVALID · " + error.message + (Number.isInteger(error.offset) ? " (byte offset " + error.offset + ")" : "");
      copy.disabled = true;
    }
  }
  selector.addEventListener("change", function () {
    input.value = samples[selector.value].hex;
    inspect();
  });
  root.querySelector("#sccp-inspect").addEventListener("click", inspect);
  root.querySelector("#sccp-clear").addEventListener("click", function () {
    input.value = "";
    selector.value = "";
    lastResult = null;
    groups.replaceChildren();
    findings.replaceChildren();
    raw.textContent = "";
    status.dataset.state = "idle";
    status.textContent = "Ready · Load a synthetic sample or paste a sanitized record.";
    copy.disabled = true;
    input.focus();
  });
  mask.addEventListener("change", function () { if (lastResult) renderResult(lastResult); });
  copy.addEventListener("click", async function () {
    if (!lastResult) return;
    var summary = parser.buildSummary(lastResult, mask.checked);
    try {
      await navigator.clipboard.writeText(summary);
      status.textContent = "VALID · Decoded summary copied using the current masking setting.";
    } catch (error) {
      status.textContent = "Copy unavailable in this browser context. Select the visible fields and copy them manually.";
    }
  });
  selector.value = "gti4";
  input.value = samples.gti4.hex;
  inspect();
})();
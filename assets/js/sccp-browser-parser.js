(function (root, factory) {
  "use strict";
  var api = factory();
  if (typeof module === "object" && module.exports) module.exports = api;
  if (root) root.SccpBrowserParser = api;
})(typeof window !== "undefined" ? window : null, function () {
  "use strict";
  var MAX_INPUT_CHARS = 8192;
  function fail(message, kind, offset) {
    var error = new Error(message);
    error.kind = kind || "invalid";
    if (Number.isInteger(offset)) error.offset = offset;
    throw error;
  }
  function normalize(input) {
    if (typeof input !== "string" || !input.trim()) fail("Input is empty. Paste a sanitized hexadecimal record.", "empty");
    if (input.length > MAX_INPUT_CHARS) fail("Input exceeds the 8,192-character limit.", "oversized");
    var source = input.trim();
    var base = 0;
    if (/^0x/i.test(source)) { source = source.slice(2); base = 2; }
    var hex = "";
    for (var i = 0; i < source.length; i += 1) {
      var ch = source[i];
      if (/\s/.test(ch) || ch === ":" || ch === "-") continue;
      if (!/[0-9a-f]/i.test(ch)) fail("Non-hex character at input position " + (i + base + 1) + ".", "non-hex", i + base + 1);
      hex += ch.toUpperCase();
    }
    if (!hex) fail("Input is empty after removing supported separators.", "empty");
    if (hex.length % 2) fail("Odd number of hexadecimal nibbles (" + hex.length + "). A complete byte is required.", "odd-length");
    return hex;
  }
  function decode(input) {
    var hex = normalize(input);
    var bytes = [];
    for (var i = 0; i < hex.length; i += 2) bytes.push(parseInt(hex.slice(i, i + 2), 16));
    if (bytes.length < 5) fail("Truncated record: a 4-byte ITU MTP3 routing label and SCCP address indicator are required.", "truncated", bytes.length);
    var word = (bytes[0] | (bytes[1] << 8) | (bytes[2] << 16) | (bytes[3] << 24)) >>> 0;
    var dpc = word & 0x3FFF;
    var opc = (word >>> 14) & 0x3FFF;
    var sls = (word >>> 28) & 0x0F;
    var fields = [
      { group: "MTP3 routing label (inferred)", name: "DPC", value: String(dpc), start: 0, end: 3 },
      { group: "MTP3 routing label (inferred)", name: "OPC", value: String(opc), start: 0, end: 3 },
      { group: "MTP3 routing label (inferred)", name: "SLS", value: String(sls), start: 0, end: 3 }
    ];
    var pos = 4;
    var ai = bytes[pos++];
    var hasPc = (ai & 1) !== 0;
    var hasSsn = (ai & 2) !== 0;
    var gti = (ai >>> 2) & 15;
    var routedOnSsn = (ai & 0x40) !== 0;
    fields.push({ group: "SCCP address", name: "Address Indicator", value: "0x" + ai.toString(16).toUpperCase().padStart(2, "0"), start: 4, end: 4 });
    fields.push({ group: "SCCP address", name: "Routing indicator", value: routedOnSsn ? "Route on SSN" : "Route on GT", start: 4, end: 4 });
    if (ai & 0x80) fields.push({ group: "Validation findings", name: "Warning", value: "National-use bit is set in the Address Indicator.", start: 4, end: 4 });
    var pointCode = null;
    var ssn = null;
    if (hasPc) {
      if (bytes.length - pos < 2) fail("Truncated SCCP address: point code requires 2 octets.", "truncated", pos);
      pointCode = bytes[pos] | (bytes[pos + 1] << 8);
      fields.push({ group: "SCCP address", name: "Point code", value: String(pointCode) + " (0x" + pointCode.toString(16).toUpperCase().padStart(4, "0") + ")", start: pos, end: pos + 1 });
      pos += 2;
    }
    if (hasSsn) {
      if (bytes.length - pos < 1) fail("Truncated SCCP address: SSN octet is missing.", "truncated", pos);
      ssn = bytes[pos];
      fields.push({ group: "SCCP address", name: "SSN", value: String(ssn), start: pos, end: pos });
      pos += 1;
    }
    if (gti < 1 || gti > 4) fail("Unsupported GTI " + gti + " (only GTI 1–4 is supported by this browser subset).", "unsupported", 4);
    var format = "GTI " + gti + " / Format " + gti;
    fields.push({ group: "Global Title", name: "Global Title Indicator", value: format, start: 4, end: 4 });
    var tt = null, np = null, es = null, nai = null, naiOdd = null;
    if (gti === 1) {
      if (bytes.length - pos < 1) fail("Truncated GT header: GTI 1 requires a NAI octet.", "truncated", pos);
      nai = bytes[pos++];
      naiOdd = (nai & 0x80) !== 0;
      fields.push({ group: "Global Title", name: "Nature of address", value: String((nai & 0x7F) >>> 1), start: pos - 1, end: pos - 1 });
      fields.push({ group: "Global Title", name: "NAI parity flag", value: naiOdd ? "Odd" : "Even", start: pos - 1, end: pos - 1 });
    } else {
      if (bytes.length - pos < 1) fail("Truncated GT header: GTI " + gti + " requires a translation type.", "truncated", pos);
      tt = bytes[pos++];
      fields.push({ group: "Global Title", name: "Translation type", value: String(tt), start: pos - 1, end: pos - 1 });
      if (gti === 3 || gti === 4) {
        if (bytes.length - pos < 1) fail("Truncated GT header: GTI " + gti + " requires an NP/ES octet.", "truncated", pos);
        var npo = bytes[pos++];
        np = npo >>> 4;
        es = npo & 15;
        fields.push({ group: "Global Title", name: "Numbering plan", value: String(np), start: pos - 1, end: pos - 1 });
        fields.push({ group: "Global Title", name: "Encoding scheme", value: String(es), start: pos - 1, end: pos - 1 });
      }
      if (gti === 4) {
        if (bytes.length - pos < 1) fail("Truncated GT header: GTI 4 requires a NAI octet.", "truncated", pos);
        nai = bytes[pos++];
        naiOdd = (nai & 0x80) !== 0;
        fields.push({ group: "Global Title", name: "Nature of address", value: String((nai & 0x7F) >>> 1), start: pos - 1, end: pos - 1 });
        fields.push({ group: "Global Title", name: "NAI parity flag", value: naiOdd ? "Odd" : "Even", start: pos - 1, end: pos - 1 });
      }
    }
    if (pos >= bytes.length) fail("No address digits follow the GT header.", "truncated", pos);
    var digitBytes = bytes.slice(pos);
    var padding = 0;
    while (digitBytes.length && digitBytes[digitBytes.length - 1] === 0xFF) { digitBytes.pop(); padding += 1; }
    if (!digitBytes.length) fail("Only 0xFF padding follows the GT header; there are no address digits.", "invalid-bcd", pos);
    var nibbles = [];
    digitBytes.forEach(function (b) { nibbles.push(b & 15, (b >>> 4) & 15); });
    var filler = nibbles[nibbles.length - 1] === 15;
    if (filler) nibbles.pop();
    if (!nibbles.length) fail("No address digits remain after the filler nibble.", "invalid-bcd", pos);
    var symbols = "0123456789*#abc";
    var digits = "";
    for (var n = 0; n < nibbles.length; n += 1) {
      if (nibbles[n] === 15) fail("Unexpected filler nibble (F) at decoded digit " + (n + 1) + ".", "invalid-bcd", pos + Math.floor(n / 2));
      digits += symbols[nibbles[n]];
    }
    if (digits.length > 15) fail("Decoded digit count " + digits.length + " exceeds the 15-digit E.164 maximum.", "invalid-bcd", pos);
    var odd = digits.length % 2 === 1;
    if (naiOdd !== null && naiOdd !== odd) fail("NAI odd/even indicator disagrees with the decoded digit count.", "parity", pos);
    if (es === 1 || es === 2) {
      if ((es === 1) !== odd) fail("Encoding scheme odd/even value disagrees with the decoded digit count.", "parity", pos);
    }
    fields.push({ group: "Global Title", name: "Decoded GT digits", value: digits, start: pos, end: bytes.length - padding - 1, identifier: true });
    var warnings = [];
    if (padding) warnings.push(padding + " trailing 0xFF padding octet(s) ignored.");
    if (/[^\d]/.test(digits)) warnings.push("TBCD symbols A–E decoded as *, #, a, b or c.");
    if (es !== null && es !== 1 && es !== 2) warnings.push("Encoding scheme " + es + " is not a BCD odd/even value; parity was not checked.");
    if (ai & 0x80) warnings.push("National-use bit set in Address Indicator.");
    if (warnings.length) warnings.forEach(function (warning) { fields.push({ group: "Validation findings", name: "Warning", value: warning, start: null, end: null }); });
    return { valid: true, normalizedHex: hex, byteLength: bytes.length, framing: "ITU MTP3 + SCCP called-party address", mtp3: { dpc: dpc, opc: opc, sls: sls, inferred: true }, sccp: { addressIndicator: ai, gti: gti, pointCode: pointCode, ssn: ssn, routedOnSsn: routedOnSsn }, gt: { format: format, translationType: tt, numberingPlan: np, encodingScheme: es, natureOfAddress: nai === null ? null : (nai & 0x7F) >>> 1, odd: odd, digits: digits }, paddingOctets: padding, warnings: warnings, fields: fields };
  }
  function maskDigits(value) {
    if (value.length <= 5) return "*".repeat(value.length);
    return value.slice(0, 3) + "*".repeat(value.length - 5) + value.slice(-2);
  }
  function displayValue(field, mask) {
    return field.identifier && mask ? maskDigits(field.value) : field.value;
  }
  function buildSummary(result, mask) {
    return [
      "SCCP GT Inspector — browser subset",
      "Status: Valid",
      "Framing: " + result.framing,
      "MTP3 (inferred): DPC " + result.mtp3.dpc + ", OPC " + result.mtp3.opc + ", SLS " + result.mtp3.sls,
      "SCCP: GTI " + result.sccp.gti + (result.sccp.ssn === null ? "" : ", SSN " + result.sccp.ssn),
      "GT: " + (mask ? maskDigits(result.gt.digits) : result.gt.digits),
      "Bytes: " + result.byteLength
    ].join("\n");
  }
  return { MAX_INPUT_CHARS: MAX_INPUT_CHARS, normalize: normalize, decode: decode, maskDigits: maskDigits, displayValue: displayValue, buildSummary: buildSummary };
});
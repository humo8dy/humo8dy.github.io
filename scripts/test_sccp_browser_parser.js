"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const parser = require("../assets/js/sccp-browser-parser.js");
let checks = 0;
function check(fn) { fn(); checks += 1; }
const samples = [
  ["GTI 4 / even", "02 48 00 51 12 06 00 12 08 99 09 10 21 32 43", 4, "999001122334"],
  ["GTI 4 / odd", "01 84 00 32 12 08 00 11 88 99 09 10 21 32 F3", 4, "99900112233"],
  ["GTI 2", "02 08 E8 13 0A 07 05 99 59 55 66 76", 2, "9995556667"],
  ["GTI 1", "01 84 00 32 06 08 06 99 89 88 77", 1, "99988877"],
  ["GTI 3", "02 08 E8 13 0E 06 00 72 32 54 76 98", 3, "23456789"],
  ["GTI 4 with point code", "02 48 00 51 13 01 0A 06 00 12 08 99 09 00 11 21 22", 4, "999000111222"]
];
samples.forEach(([name, hex, gti, digits]) => check(() => {
  const out = parser.decode(hex);
  assert.equal(out.valid, true, name);
  assert.equal(out.sccp.gti, gti, name);
  assert.equal(out.gt.digits, digits, name);
}));
check(() => assert.equal(parser.decode("0x02:48-00 51 12 06 00 12 08 99 09 10 21 32 43").gt.digits, "999001122334"));
check(() => assert.equal(parser.decode(samples[0][1] + " FF").paddingOctets, 1));
check(() => assert.equal(parser.decode(samples[0][1]).mtp3.dpc, 2050));
check(() => assert.equal(parser.decode(samples[0][1]).mtp3.opc, 1025));
check(() => assert.equal(parser.decode(samples[0][1]).mtp3.sls, 5));
check(() => assert.equal(parser.decode(samples[5][1]).sccp.pointCode, 0x0A01));
check(() => assert.equal(parser.maskDigits("999001122334"), "999*******34"));
check(() => assert.equal(parser.maskDigits("12345"), "*****"));
check(() => assert.match(parser.buildSummary(parser.decode(samples[0][1]), true), /999\*{7}34/));
check(() => assert.match(parser.buildSummary(parser.decode(samples[0][1]), false), /999001122334/));
const bad = [
  ["empty", "", "empty"],
  ["non-hex", "02 48 00 51 12 06 00 12 08 9G", "non-hex"],
  ["odd nibble", "02 48 00 51 12 06 00 12 08 9", "odd-length"],
  ["truncated framing", "02 48 00", "truncated"],
  ["truncated GT header", "02 48 00 51 12 06 00", "truncated"],
  ["unsupported GTI", "02 48 00 51 00 06 00", "unsupported"],
  ["invalid BCD filler", "02 48 00 51 12 06 00 12 08 99 F9 10 21 32 43", "invalid-bcd"],
  ["NAI parity", "02 48 00 51 12 08 00 11 88 99 09 10 21 32 43", "parity"],
  ["only padding", "02 48 00 51 12 06 00 12 08 FF FF", "invalid-bcd"],
  ["XSS-looking input", "<script>alert(1)</script>", "non-hex"],
  ["oversized", "A".repeat(parser.MAX_INPUT_CHARS + 1), "oversized"]
];
bad.forEach(([name, hex, kind]) => check(() => assert.throws(() => parser.decode(hex), e => e.kind === kind, name)));
check(() => assert.equal(parser.decode(samples[0][1] + " FF FF").paddingOctets, 2));
check(() => assert.throws(() => parser.decode("02 48 00 51 12 06 00 12 08 99 F9 10 21 32 43"), /Unexpected filler/));
check(() => assert.throws(() => parser.decode("02 48 00 51 12 06 00 12 08 99 09 10 21 32 54 76 98"), /15-digit/));
const uiSource = fs.readFileSync("assets/js/sccp-demo.js", "utf8");
check(() => assert.doesNotMatch(uiSource, /innerHTML|outerHTML|insertAdjacentHTML|localStorage|sessionStorage|sendBeacon|XMLHttpRequest|fetch\s*\(/));
check(() => assert.match(uiSource, /textContent/));
check(() => assert.match(uiSource, /navigator\.clipboard\.writeText/));
console.log("SCCP browser parser: " + checks + " checks passed.");
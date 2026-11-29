import assert from "node:assert/strict";
import { parseBudgetInput } from "./intake.js";

const cases = [
  ["40,000–90,000 AED", 70000],
  ["40,000-90,000 AED", 70000],
  ["90,000–180,000 AED", 140000],
  ["Under 40,000 AED", 35000],
  ["180,000+ AED", 200000],
  ["70000", 70000],
  ["70k", 70000],
  [70000, 70000],
  [4_000_090_000, null],
  ["flexible", null],
  ["", null],
  [null, null],
];

for (const [input, expected] of cases) {
  const actual = parseBudgetInput(input);
  assert.equal(
    actual,
    expected,
    `parseBudgetInput(${JSON.stringify(input)}) → ${actual}, expected ${expected}`
  );
}

// Legacy bug: stripping non-digits concatenated the range.
const legacyBug = Number("40,000–90,000 AED".replace(/[^\d.]/g, ""));
assert.equal(legacyBug, 4000090000);
assert.notEqual(parseBudgetInput("40,000–90,000 AED"), legacyBug);

console.log(`ok - ${cases.length} parseBudgetInput cases`);

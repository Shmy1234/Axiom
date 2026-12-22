const assert = require("node:assert/strict");
const { readFileSync } = require("node:fs");
const { join } = require("node:path");
const { runInNewContext } = require("node:vm");

const template = readFileSync(join(__dirname, "../src/axiom/dashboard/template.html"), "utf8");
const formatting = template.slice(template.indexOf("  const sig ="), template.indexOf("  const law ="));
const ticks = template.slice(template.indexOf("  function linTicks"), template.indexOf("  function path("));

function checkAxes() {
  const push = Array.prototype.push;
  Array.prototype.push = function (...items) {
    assert(this.length < 16, "tick generation exceeded the safety limit");
    return push.apply(this, items);
  };

  function labels(end) {
    const values = linTicks(0, end, 6);
    assert(values.length >= 2 && values.length <= 7);
    assert.equal(values[0], 0);
    const text = values.map(tickFmt);
    assert.equal(new Set(text).size, values.length);
    values.forEach((value, i) => {
      assert(Number.isFinite(value) && value >= 0 && value <= end);
      if (i) {
        assert(value > values[i - 1]);
        assert(Math.abs(Number(text[i]) / value - 1) < 0.005);
      }
    });
    return text.join(" ");
  }

  assert.equal(labels(10), "0 2 4 6 8 10");
  assert.equal(labels(0.3), "0 0.05 0.1 0.15 0.2 0.25 0.3");
  assert.equal(labels(5e-12), "0 1e-12 2e-12 3e-12 4e-12 5e-12");
  assert.equal(labels(5e-21), "0 1e-21 2e-21 3e-21 4e-21 5e-21");
  for (let exponent = -323; exponent <= 0; exponent++) labels(5 * 10 ** exponent);
  for (let i = 1; i <= 10000; i++) labels(i * Number.MIN_VALUE);
  assert.deepEqual(linTicks(1, 1 + Number.EPSILON, 6), [1, 1 + Number.EPSILON]);
  assert.deepEqual(linTicks(1, 1, 6), [1]);
  assert.deepEqual(logTicks(1, 10), [1, 2, 5, 10]);
  assert.deepEqual(logTicks(1, Infinity), []);
  assert.deepEqual(logTicks(0, 10), []);
  assert.deepEqual(logTicks(-1, 10), []);
}

runInNewContext([formatting, ticks, checkAxes.toString(), "checkAxes()"].join("\n"), { assert }, { timeout: 2000 });

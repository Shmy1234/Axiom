const assert = require("node:assert/strict");
const { readFileSync } = require("node:fs");
const { join } = require("node:path");
const { runInNewContext } = require("node:vm");

const template = readFileSync(join(__dirname, "../src/axiom/dashboard/template.html"), "utf8");
const formatting = template.slice(template.indexOf("  const sig ="), template.indexOf("  const law ="));
const chart = template.slice(template.indexOf("  function frame("), template.indexOf("  function path("));

function svg(tag, attrs) {
  return { tag, attrs, children: [], append(child) { this.children.push(child); } };
}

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
  const narrow = frame({ width: 488, x: [0, 61 * Number.MIN_VALUE], y: [1, 2], logY: true });
  const axis = narrow.root.children.find(node => node.tag === "g");
  const times = axis.children.filter(node =>
    node.tag === "text" && !node.attrs.class && node.attrs["text-anchor"] === "middle"
  );
  assert.deepEqual(times.map(node => node.attrs.text), ["0", "1e-322", "2e-322", "2.96e-322"]);

  for (const value of [Number.MIN_VALUE, 2 * Number.MIN_VALUE]) {
    const plot = frame({ x: [0, 1], y: [value * .8, value * 1.25], logY: true });
    const mid = plot.m.t + plot.ih / 2;
    assert.equal(plot.sy(value), mid);
    const axis = plot.root.children.find(node => node.tag === "g");
    const labels = axis.children.filter(node => node.attrs["text-anchor"] === "end");
    assert.equal(labels.length, 1);
    assert.equal(labels[0].attrs.text, String(value));
    assert.equal(labels[0].attrs.y, mid + 4);
  }
  for (const bad of [0, -1, Infinity, NaN]) assert.deepEqual(logTicks(bad, bad), []);
  assert.deepEqual(logTicks(1, 10), [1, 2, 5, 10]);
  assert.deepEqual(logTicks(1, Infinity), []);
  assert.deepEqual(logTicks(0, 10), []);
  assert.deepEqual(logTicks(-1, 10), []);
}

runInNewContext([formatting, chart, svg.toString(), checkAxes.toString(), "checkAxes()"].join("\n"), { assert }, { timeout: 2000 });

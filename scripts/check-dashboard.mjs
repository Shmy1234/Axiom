import assert from "node:assert/strict";
import { execFile } from "node:child_process";
import { existsSync } from "node:fs";
import { readFile } from "node:fs/promises";
import { createServer } from "node:http";
import { promisify } from "node:util";
import vm from "node:vm";

const execFileAsync = promisify(execFile);
const root = new URL("../", import.meta.url);
const routes = new Map([
  ["/", "tests/dashboard-checks.html"],
  ["/template", "src/axiom/dashboard/template.html"],
]);

function httpUrl(port, path = "/") {
  return ["http:", "", `127.0.0.1:${port}${path}`].join("/");
}

function startServer() {
  return new Promise((resolve, reject) => {
    const server = createServer(async (request, response) => {
      const path = routes.get(request.url);
      if (!path) {
        response.writeHead(404).end();
        return;
      }
      try {
        const content = await readFile(new URL(path, root));
        response.writeHead(200, { "Content-Type": "text/html; charset=utf-8" }).end(content);
      } catch {
        response.writeHead(500).end("Could not read the dashboard checks.");
      }
    });
    server.on("error", reject);
    server.listen(0, "127.0.0.1", () => resolve(server));
  });
}

function parseHex(hex) {
  const clean = hex.replace("#", "");
  const r = parseInt(clean.slice(0, 2), 16) / 255;
  const g = parseInt(clean.slice(2, 4), 16) / 255;
  const b = parseInt(clean.slice(4, 6), 16) / 255;
  return [r, g, b];
}

function luminance(hex) {
  const [r, g, b] = parseHex(hex).map((c) => (c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4));
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
}

function contrastRatio(hexA, hexB) {
  const a = luminance(hexA);
  const b = luminance(hexB);
  const hi = Math.max(a, b);
  const lo = Math.min(a, b);
  return (hi + 0.05) / (lo + 0.05);
}

function extractThemeVars(cssText, selector) {
  const escaped = selector.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  const match = cssText.match(new RegExp(escaped + "\\s*\\{([^}]+)\\}"));
  assert.ok(match, `Missing CSS block for ${selector}`);
  const vars = {};
  for (const [, name, value] of match[1].matchAll(/(--[a-z0-9-]+)\s*:\s*(#[0-9a-fA-F]{6})\b/g)) {
    vars[name] = value.toLowerCase();
  }
  return vars;
}

function extractDashboardScript(html) {
  const match = html.match(/<script>([\s\S]*?)<\/script>/);
  assert.ok(match, "Missing inline dashboard script");
  return match[1];
}

function createFakeDom(payloadText, initialHash = "", opts = {}) {
  const prefersLight = !!opts.prefersLight;
  const doc = {
    activeElement: null,
    documentElement: null,
    createElement(tag) {
      return new FakeElement(tag.toLowerCase(), doc);
    },
    createElementNS(_ns, tag) {
      return new FakeElement(tag.toLowerCase(), doc);
    },
    getElementById(id) {
      return doc.documentElement.querySelector("#" + id);
    },
    querySelector(sel) {
      return doc.documentElement.querySelector(sel);
    },
    querySelectorAll(sel) {
      return doc.documentElement.querySelectorAll(sel);
    },
  };

  class FakeElement {
    constructor(tag, ownerDocument) {
      this.tagName = tag.toUpperCase();
      this.ownerDocument = ownerDocument;
      this.attrs = new Map();
      this.children = [];
      this.parentElement = null;
      this.listeners = new Map();
      this.disabled = false;
      this.checked = false;
      this._text = "";
      this._value = "";
      this.dataset = new Proxy(
        {},
        {
          get: (_target, prop) => this.attrs.get("data-" + String(prop)),
          set: (_target, prop, value) => {
            this.attrs.set("data-" + String(prop), String(value));
            return true;
          },
        },
      );
    }

    get id() {
      return this.attrs.get("id") || "";
    }

    set id(v) {
      this.attrs.set("id", String(v));
    }

    get className() {
      return this.attrs.get("class") || "";
    }

    get value() {
      if (this.tagName === "SELECT") {
        if (this._value) return this._value;
        const first = this.children.find((c) => c.tagName === "OPTION");
        return first ? first.attrs.get("value") || "" : "";
      }
      return this._value;
    }

    set value(v) {
      this._value = String(v);
    }

    get textContent() {
      if (this.children.length === 0) return this._text;
      return this._text + this.children.map((c) => (typeof c === "string" ? c : c.textContent)).join("");
    }

    set textContent(v) {
      this.children = [];
      this._text = String(v);
    }

    setAttribute(name, value) {
      this.attrs.set(name, String(value));
      if (name === "disabled") this.disabled = true;
      if (name === "checked") this.checked = value !== "false" && value !== false;
    }

    getAttribute(name) {
      return this.attrs.has(name) ? this.attrs.get(name) : null;
    }

    removeAttribute(name) {
      this.attrs.delete(name);
      if (name === "disabled") this.disabled = false;
      if (name === "checked") this.checked = false;
    }

    append(...nodes) {
      for (const node of nodes) {
        if (node == null) continue;
        if (typeof node === "string") {
          const textNode = new FakeElement("#text", this.ownerDocument);
          textNode._text = node;
          textNode.parentElement = this;
          this.children.push(textNode);
        } else {
          node.parentElement = this;
          this.children.push(node);
        }
      }
    }

    replaceChildren(...nodes) {
      this.children = [];
      this._text = "";
      this.append(...nodes);
    }

    addEventListener(type, fn) {
      if (!this.listeners.has(type)) this.listeners.set(type, []);
      this.listeners.get(type).push(fn);
    }

    dispatchEvent(event) {
      event.target = event.target || this;
      event.preventDefault = event.preventDefault || (() => {});
      let cursor = this;
      while (cursor) {
        const handlers = cursor.listeners.get(event.type) || [];
        for (const fn of handlers) fn(event);
        if (!event.bubbles) break;
        cursor = cursor.parentElement;
      }
    }

    click() {
      if (this.disabled) return;
      this.dispatchEvent({ type: "click", bubbles: true, target: this });
    }

    focus() {
      this.ownerDocument.activeElement = this;
    }

    scrollIntoView() {}

    closest(selector) {
      let cursor = this;
      while (cursor) {
        if (matchesSimple(cursor, selector)) return cursor;
        cursor = cursor.parentElement;
      }
      return null;
    }

    querySelector(selector) {
      return this.querySelectorAll(selector)[0] || null;
    }

    querySelectorAll(selector) {
      const results = [];
      const parts = selector.trim().split(/\s+/);
      const walk = (node) => {
        for (const child of node.children) {
          if (child.tagName !== "#TEXT" && matchesChain(child, parts)) results.push(child);
          walk(child);
        }
      };
      walk(this);
      return results;
    }
  }

  function matchesSimple(node, sel) {
    if (!node || node.tagName === "#TEXT") return false;
    let rest = sel;
    const tagMatch = rest.match(/^[a-zA-Z0-9_-]+/);
    if (tagMatch) {
      if (node.tagName !== tagMatch[0].toUpperCase()) return false;
      rest = rest.slice(tagMatch[0].length);
    }
    while (rest.length) {
      if (rest.startsWith("#")) {
        const m = rest.match(/^#([a-zA-Z0-9_-]+)/);
        if (!m || node.id !== m[1]) return false;
        rest = rest.slice(m[0].length);
      } else if (rest.startsWith(".")) {
        const m = rest.match(/^\.([a-zA-Z0-9_-]+)/);
        const classes = node.className.split(/\s+/).filter(Boolean);
        if (!m || !classes.includes(m[1])) return false;
        rest = rest.slice(m[0].length);
      } else if (rest.startsWith("[")) {
        const m = rest.match(/^\[([a-zA-Z0-9_-]+)(?:="([^"]*)")?\]/);
        if (!m) return false;
        const val = node.getAttribute(m[1]);
        if (m[2] == null) {
          if (val == null) return false;
        } else if (val !== m[2]) {
          return false;
        }
        rest = rest.slice(m[0].length);
      } else {
        return false;
      }
    }
    return true;
  }

  function matchesChain(node, parts) {
    if (!matchesSimple(node, parts[parts.length - 1])) return false;
    let index = parts.length - 2;
    let cursor = node.parentElement;
    while (index >= 0 && cursor) {
      if (matchesSimple(cursor, parts[index])) index -= 1;
      cursor = cursor.parentElement;
    }
    return index < 0;
  }

  const htmlEl = new FakeElement("html", doc);
  htmlEl.dataset.theme = "dark";
  const bodyEl = new FakeElement("body", doc);
  const metaEl = new FakeElement("div", doc);
  metaEl.id = "meta";
  const themeEl = new FakeElement("button", doc);
  themeEl.id = "theme";
  themeEl.setAttribute("aria-label", "Switch to light theme");
  themeEl.setAttribute("aria-pressed", "false");
  themeEl.textContent = "Light";
  const mainEl = new FakeElement("main", doc);
  mainEl.id = "main";
  const dataEl = new FakeElement("script", doc);
  dataEl.id = "axiom-data";
  dataEl.textContent = payloadText;
  bodyEl.append(metaEl, themeEl, mainEl, dataEl);
  htmlEl.append(bodyEl);
  doc.documentElement = htmlEl;

  const storage = new Map();
  const winListeners = new Map();
  const location = { hash: initialHash };
  const history = {
    pushState(_state, _title, url) {
      location.hash = url.startsWith("#") ? url : "#" + url;
    },
  };
  const windowObj = {
    document: doc,
    location,
    history,
    localStorage: {
      getItem: (k) => (storage.has(k) ? storage.get(k) : null),
      setItem: (k, v) => storage.set(k, String(v)),
    },
    getComputedStyle: () => ({
      getPropertyValue: (name) => (name === "--accent" ? "#fbbf24" : "#9aa3ae"),
    }),
    matchMedia: (query) => ({
      matches: query.includes("prefers-color-scheme: light")
        ? prefersLight
        : query.includes("prefers-reduced-motion"),
    }),
    setInterval: () => 1,
    clearInterval: () => {},
    URLSearchParams,
    addEventListener(type, fn) {
      if (!winListeners.has(type)) winListeners.set(type, []);
      winListeners.get(type).push(fn);
    },
    dispatchHashChange(nextHash) {
      location.hash = nextHash;
      for (const fn of winListeners.get("hashchange") || []) fn();
    },
  };
  return { doc, windowObj, storage };
}

function sampleFixture() {
  const step1 = {
    experiment: { n0: 10, times: [2, 4] },
    observation: { cost: 1.2, values: [20, 40] },
    spent: 1.2,
    posterior: { logistic: 0.72, gompertz: 0.28 },
    truth: { times: [2, 4], values: [20, 40] },
    fits: {
      logistic: { curve: { times: [2, 4], values: [19, 41] }, parameters: { rate: 1, capacity: 100 }, log_rss: 0.05 },
      gompertz: { curve: { times: [2, 4], values: [18, 42] }, parameters: { rate: 0.8, capacity: 110 }, log_rss: 0.14 },
    },
  };
  const step2 = {
    experiment: { n0: 30, times: [2, 4] },
    observation: { cost: 1.2, values: [48, 72] },
    spent: 2.4,
    posterior: { logistic: 0.98, gompertz: 0.02 },
    truth: { times: [2, 4], values: [48, 72] },
    fits: {
      logistic: { curve: { times: [2, 4], values: [47, 73] }, parameters: { rate: 1, capacity: 100 }, log_rss: 0.02 },
      gompertz: { curve: { times: [2, 4], values: [45, 76] }, parameters: { rate: 0.75, capacity: 108 }, log_rss: 0.19 },
    },
  };
  const ppStep = {
    experiment: { prey0: 30, predator0: 10, times: [2, 4] },
    observation: { cost: 1.2, prey: [25, 18], predator: [12, 15] },
    spent: 1.2,
    posterior: { lotka_volterra: 0.96, holling_ii: 0.04 },
    truth: { times: [2, 4], prey: [25, 18], predator: [12, 15] },
    fits: {
      lotka_volterra: {
        curve: { times: [2, 4], prey: [24, 19], predator: [12, 14.8] },
        parameters: { prey_growth: 1, predation: 0.05, conversion: 0.02, predator_death: 0.8 },
        log_rss: 0.03,
      },
      holling_ii: {
        curve: { times: [2, 4], prey: [26, 17], predator: [11.5, 15.6] },
        parameters: { prey_growth: 1, predation: 0.05, conversion: 0.02, predator_death: 0.8, handling: 0.3 },
        log_rss: 0.12,
      },
    },
  };
  return {
    label: "synthetic simulation",
    config: "node-test-fixture",
    settings: { noise_std: 0.3, seeds: [0], episode_budget: 2.4, threshold: 0.95 },
    runtime_seconds: { value: 1.2, label: "measured" },
    identification_cost: [
      { domain: "growth", selector: "random", identified: 1, mean: null, ci_low: null, ci_high: null },
      { domain: "growth", selector: "expected_information_gain", identified: 2, mean: 2.1, ci_low: 1.5, ci_high: 2.7 },
    ],
    rows: [
      { domain: "growth", selector: "random", truth_kind: "development", budget: 2.4, episodes: 1, correct: 1, rate: 1, ci_low: 0.2, ci_high: 1 },
      { domain: "growth", selector: "expected_information_gain", truth_kind: "held_out", budget: 2.4, episodes: 1, correct: 0, rate: 0, ci_low: 0, ci_high: 0.8 },
    ],
    episodes: [
      {
        file: "growth-random-logistic-0.json",
        domain: "growth",
        selector: "random",
        seed: 0,
        truth: "logistic",
        truth_kind: "development",
        truth_parameters: { rate: 1, capacity: 100 },
        library: ["logistic", "gompertz"],
        threshold: 0.95,
        decision: "logistic",
        steps: [step1, step2],
      },
      {
        file: "growth-expected_information_gain-richards-0.json",
        domain: "growth",
        selector: "expected_information_gain",
        seed: 0,
        truth: "richards",
        truth_kind: "held_out",
        truth_parameters: { rate: 1, capacity: 100, shape: 4 },
        library: ["logistic", "gompertz"],
        threshold: 0.95,
        decision: "logistic",
        steps: [step1, step2],
      },
      {
        file: "predator_prey-query_by_committee-lotka_volterra-0.json",
        domain: "predator_prey",
        selector: "query_by_committee",
        seed: 0,
        truth: "lotka_volterra",
        truth_kind: "development",
        truth_parameters: { prey_growth: 1, predation: 0.05, conversion: 0.02, predator_death: 0.8 },
        library: ["lotka_volterra", "holling_ii"],
        threshold: 0.95,
        decision: "lotka_volterra",
        steps: [ppStep],
      },
    ],
  };
}

function runDashboardInVm(scriptText, payload, initialHash = "", opts = {}) {
  const payloadText = typeof payload === "string" ? payload : JSON.stringify(payload);
  const env = createFakeDom(payloadText, initialHash, opts);
  const context = vm.createContext({
    window: env.windowObj,
    document: env.doc,
    location: env.windowObj.location,
    history: env.windowObj.history,
    localStorage: env.windowObj.localStorage,
    getComputedStyle: env.windowObj.getComputedStyle,
    matchMedia: env.windowObj.matchMedia,
    URLSearchParams,
  });
  new vm.Script(scriptText, { filename: "template.html" }).runInContext(context);
  return env;
}

function findChrome() {
  const candidates = [
    process.env.CHROME_PATH,
    "C:/Program Files/Google/Chrome/Application/chrome.exe",
    "C:/Program Files (x86)/Google/Chrome/Application/chrome.exe",
    "/usr/bin/google-chrome",
    "/usr/bin/chromium",
    "/usr/bin/chromium-browser",
  ].filter(Boolean);
  return candidates.find((p) => existsSync(p)) || null;
}

async function runBrowserSuite() {
  const chrome = findChrome();
  assert.ok(chrome, "Chrome executable not found; set CHROME_PATH or install Chrome");
  const server = await startServer();
  try {
    const url = httpUrl(server.address().port, "/");
    const { stdout } = await execFileAsync(
      chrome,
      [
        "--headless=new",
        "--disable-gpu",
        "--no-first-run",
        "--no-default-browser-check",
        "--virtual-time-budget=8000",
        "--dump-dom",
        url,
      ],
      { maxBuffer: 10 * 1024 * 1024 },
    );
    const titleMatch = stdout.match(/<title>([^<]+)<\/title>/);
    assert.ok(titleMatch, "Missing browser check page title");
    assert.equal(titleMatch[1], "PASS: Axiom dashboard checks", `Browser suite title: ${titleMatch[1]}`);
    const passes = [...stdout.matchAll(/<li class="pass">([^<]+)<\/li>/g)].map((m) => m[1]);
    const fails = [...stdout.matchAll(/<li class="fail">([^<]+)<\/li>/g)].map((m) => m[1]);
    assert.equal(fails.length, 0, `Browser checks failed: ${fails.join("; ")}`);
    assert.ok(passes.length >= 11, `Expected at least 11 passing browser checks, got ${passes.length}`);
    return passes.length;
  } finally {
    await new Promise((resolve) => server.close(resolve));
  }
}

async function runAutomatedChecks(withBrowser) {
  const templateHtml = await readFile(new URL("src/axiom/dashboard/template.html", root), "utf-8");
  const browserHtml = await readFile(new URL("tests/dashboard-checks.html", root), "utf-8");
  const dashboardScript = extractDashboardScript(templateHtml);
  const results = [];

  async function test(name, fn) {
    try {
      await fn();
      results.push({ name, ok: true });
      console.log(`PASS  ${name}`);
    } catch (error) {
      results.push({ name, ok: false, error });
      console.error(`FAIL  ${name}: ${error.message}`);
    }
  }

  await test("Template HTML structure and self-contained offline invariants", () => {
    assert.ok(templateHtml.startsWith("<!DOCTYPE html>"));
    assert.ok(templateHtml.includes('<html lang="en" data-theme="dark">'));
    assert.ok(templateHtml.includes('class="skip" href="#main"'));
    assert.ok(templateHtml.includes('<main id="main" tabindex="-1">'));
    assert.ok(templateHtml.includes("<noscript>"));
    assert.ok(templateHtml.includes("__AXIOM_DATA__"));
    assert.ok(!templateHtml.includes("<!--"), "HTML comments are forbidden");
    assert.ok(!/\ssrc=/.test(templateHtml), "External script or media src forbidden");
    assert.ok(!/href="http/.test(templateHtml), "External stylesheet or link href forbidden");
  });

  await test("Embedded dashboard and browser-check JavaScript syntax", () => {
    new vm.Script(dashboardScript, { filename: "template.html" });
    const browserScriptMatch = browserHtml.match(/<script type="module">([\s\S]*?)<\/script>/);
    assert.ok(browserScriptMatch, "Missing module script in tests/dashboard-checks.html");
    new vm.Script(`(async () => {\n${browserScriptMatch[1]}\n})`, { filename: "dashboard-checks.html" });
  });

  await test("Dark and light theme tokens satisfy WCAG AA contrast ratios", () => {
    const styleMatch = templateHtml.match(/<style>([\s\S]*?)<\/style>/);
    assert.ok(styleMatch, "Missing style block");
    const themes = [
      ["dark", extractThemeVars(styleMatch[1], ":root")],
      ["light", extractThemeVars(styleMatch[1], '[data-theme="light"]')],
    ];
    for (const [label, vars] of themes) {
      for (const token of ["--text", "--muted", "--faint", "--accent-text", "--ok", "--bad", "--info"]) {
        const onPanel = contrastRatio(vars[token], vars["--panel"]);
        const onBg = contrastRatio(vars[token], vars["--bg"]);
        assert.ok(onPanel >= 4.5, `${label} ${token} on --panel contrast ${onPanel.toFixed(2)} < 4.5`);
        assert.ok(onBg >= 4.5, `${label} ${token} on --bg contrast ${onBg.toFixed(2)} < 4.5`);
      }
      const accentBtn = contrastRatio(vars["--accent-ink"], vars["--accent"]);
      assert.ok(accentBtn >= 4.5, `${label} --accent-ink on --accent contrast ${accentBtn.toFixed(2)} < 4.5`);
      for (const token of ["--control-line", "--s-random", "--s-space", "--s-qbc", "--s-eig", "--h-a", "--h-b"]) {
        const ratio = contrastRatio(vars[token], vars["--panel"]);
        assert.ok(ratio >= 3.0, `${label} ${token} on --panel contrast ${ratio.toFixed(2)} < 3.0`);
      }
    }
  });

  await test("VM replay, step controls, outcome/selector filters, and URL-fragment roundtrip", () => {
    const fixture = sampleFixture();
    const { doc, windowObj } = runDashboardInVm(dashboardScript, fixture);
    assert.equal(doc.querySelector("#pick-truth").value, "logistic");
    assert.ok(doc.querySelector("#step-pos").textContent.includes("Showing all 2"));
    doc.querySelector("#step-prev").click();
    assert.ok(doc.querySelector("#step-pos").textContent.includes("Step 1 of 2"));
    assert.equal(doc.querySelector("#step-prev").disabled, true);
    doc.querySelector("#step-all").click();
    assert.equal(doc.querySelector("#step-all").getAttribute("aria-pressed"), "true");
    assert.equal(doc.querySelectorAll(".fit-curve").length, 2);
    assert.equal(doc.querySelectorAll(".truth-curve").length, 2);
    const showTruth = doc.querySelector("#show-truth");
    showTruth.checked = false;
    showTruth.dispatchEvent({ type: "change", bubbles: true });
    assert.equal(doc.querySelectorAll(".truth-curve").length, 0);
    showTruth.checked = true;
    showTruth.dispatchEvent({ type: "change", bubbles: true });
    assert.equal(doc.querySelectorAll(".truth-curve").length, 2);

    const playBtn = doc.querySelector("#step-play");
    playBtn.click();
    assert.equal(playBtn.getAttribute("aria-pressed"), "true");
    assert.equal(playBtn.textContent, "Pause");
    playBtn.click();
    assert.equal(playBtn.getAttribute("aria-pressed"), "false");
    assert.equal(playBtn.textContent, "Play");

    doc.querySelector("#next-run").click();
    assert.equal(doc.querySelector("#pick-truth").value, "richards");
    assert.ok(doc.querySelector(".caveat").textContent.includes("Held-out law"));
    doc.querySelector("#next-run").click();
    assert.equal(doc.querySelector("#pick-domain").value, "predator_prey");

    doc.querySelector('[data-f="wrong"]').click();
    doc.querySelector('[data-s="expected_information_gain"]').click();
    assert.ok(windowObj.location.hash.includes("filter=wrong"));
    assert.ok(windowObj.location.hash.includes("selector=expected_information_gain"));
    assert.equal(doc.querySelectorAll("tr[data-file]").length, 1);

    windowObj.dispatchHashChange("#run=growth-expected_information_gain-richards-0&filter=held_out&selector=expected_information_gain");
    assert.equal(doc.querySelector("#pick-truth").value, "richards");
    assert.equal(doc.querySelector('[data-f="held_out"]').getAttribute("aria-pressed"), "true");
    assert.equal(doc.querySelector('[data-s="expected_information_gain"]').getAttribute("aria-pressed"), "true");

    windowObj.dispatchHashChange("");
    assert.equal(doc.querySelector('[data-f="all"]').getAttribute("aria-pressed"), "true");
    assert.equal(doc.querySelector('[data-s="all"]').getAttribute("aria-pressed"), "true");
  });

  await test("VM keyboard navigation, focus handoff, and theme toggle state", () => {
    const { doc, storage } = runDashboardInVm(dashboardScript, sampleFixture());
    const outcomeChip = doc.querySelector('[data-f="all"]');
    outcomeChip.focus();
    outcomeChip.dispatchEvent({ type: "keydown", key: "ArrowRight", bubbles: true });
    assert.equal(doc.activeElement, doc.querySelector('[data-f="abstained"]'));
    doc.activeElement.dispatchEvent({ type: "keydown", key: "End", bubbles: true });
    assert.equal(doc.activeElement, doc.querySelector('[data-f="held_out"]'));

    const rowButtons = doc.querySelectorAll("tr[data-file] button");
    rowButtons[0].focus();
    rowButtons[0].dispatchEvent({ type: "keydown", key: "ArrowDown", bubbles: true });
    assert.equal(doc.activeElement, rowButtons[1]);
    rowButtons[1].click();
    assert.equal(doc.activeElement, doc.querySelector("#pick-domain"));

    const themeBtn = doc.querySelector("#theme");
    themeBtn.focus();
    themeBtn.click();
    assert.equal(doc.documentElement.dataset.theme, "light");
    assert.equal(storage.get("axiom-theme"), "light");
    assert.equal(themeBtn.getAttribute("aria-pressed"), "true");
    assert.equal(themeBtn.getAttribute("aria-label"), "Switch to dark theme");
    assert.equal(doc.activeElement, themeBtn);

    const lightEnv = runDashboardInVm(dashboardScript, sampleFixture(), "", { prefersLight: true });
    assert.equal(lightEnv.doc.documentElement.dataset.theme, "light");
    assert.equal(lightEnv.doc.querySelector("#theme").getAttribute("aria-pressed"), "true");
  });

  await test("VM empty run, empty filter, malformed JSON, and runtime error states", () => {
    const emptyEnv = runDashboardInVm(dashboardScript, { ...sampleFixture(), episodes: [] });
    assert.ok(emptyEnv.doc.querySelector("#main").textContent.includes("no episodes"));

    const filterEnv = runDashboardInVm(dashboardScript, sampleFixture());
    filterEnv.doc.querySelector('[data-f="abstained"]').click();
    assert.ok(filterEnv.doc.querySelector("#main").textContent.includes("No episodes match"));

    const malformedEnv = runDashboardInVm(dashboardScript, "{");
    const alert = malformedEnv.doc.querySelector('[role="alert"]');
    assert.ok(alert && alert.textContent.includes("python -m axiom.demo"));

    const brokenEnv = runDashboardInVm(dashboardScript, { episodes: [{}] });
    const errAlert = brokenEnv.doc.querySelector('[role="alert"]');
    assert.ok(errAlert && errAlert.textContent.includes("could not be displayed"));
  });

  await test("VM accessibility semantics across tables, regions, and live status", () => {
    const { doc } = runDashboardInVm(dashboardScript, sampleFixture());
    const tables = doc.querySelectorAll("table");
    assert.ok(tables.length >= 3);
    for (const table of tables) {
      assert.ok(table.querySelector("caption"), "Table missing caption");
      for (const th of table.querySelectorAll("th")) {
        assert.equal(th.getAttribute("scope"), "col");
      }
    }
    assert.equal(doc.querySelectorAll("tr[aria-selected]").length, 0);
    assert.ok(doc.querySelector("dl.decision dt"));
    for (const region of doc.querySelectorAll(".scroll")) {
      assert.equal(region.getAttribute("role"), "region");
      assert.equal(region.getAttribute("tabindex"), "0");
      assert.ok(region.getAttribute("aria-label"));
    }
    assert.ok(doc.querySelectorAll('[aria-live="polite"]').length >= 2);
  });

  if (withBrowser) {
    await test("Headless Chrome browser regression suite (tests/dashboard-checks.html)", async () => {
      const count = await runBrowserSuite();
      console.log(`      verified ${count} browser checks in headless Chrome`);
    });
  }

  const failed = results.filter((r) => !r.ok);
  console.log(`\nDashboard checks: ${results.length - failed.length}/${results.length} passed.`);
  if (failed.length) process.exit(1);
}

const args = new Set(process.argv.slice(2));
if (args.has("--serve")) {
  const server = await startServer();
  console.log(`Open ${httpUrl(server.address().port, "/")} to run browser checks. Ctrl+C stops the server.`);
} else {
  await runAutomatedChecks(args.has("--browser"));
}

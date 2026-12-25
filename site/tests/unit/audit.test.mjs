import { afterEach, expect, test, vi } from "vitest";
import { launch } from "chrome-launcher";
import lighthouse from "lighthouse";

vi.mock("chrome-launcher", () => ({ launch: vi.fn() }));
vi.mock("lighthouse", () => ({ default: vi.fn() }));

const kill = vi.fn();
const originalExit = process.exitCode;

afterEach(() => {
  process.exitCode = originalExit;
  vi.restoreAllMocks();
  vi.resetAllMocks();
  vi.resetModules();
});

function run(performance = 1, accessibility = 1, diagnostics = {}) {
  const log = vi.spyOn(console, "log").mockImplementation(() => {});
  launch.mockResolvedValue({ port: 3172, kill });
  const scores = [performance].flat();
  lighthouse.mockImplementation(async () => ({
    lhr: {
      categories: {
        performance: { score: scores.length > 1 ? scores.shift() : scores[0] },
        accessibility: { score: accessibility },
      },
      audits: {
        "largest-contentful-paint": { numericValue: 1 },
        "cumulative-layout-shift": { numericValue: 2 },
        "total-blocking-time": { numericValue: 3 },
        "speed-index": { numericValue: 4 },
        "first-contentful-paint": { numericValue: 5 },
        diagnostics,
      },
    },
  }));
  return { log, audit: () => import("../../scripts/audit.mjs") };
}

test.each([
  [0.9, 0.9, originalExit],
  [1, 0.89, 1],
  [0.89, 0.89, 1],
])(
  "scores %s and %s decide on the first run before reporting",
  async (performance, accessibility, exit) => {
    const { log, audit } = run(performance, accessibility, {
      details: {
        items: [{ totalTaskTime: 12.34, numTasksOver50ms: 0, url: "private" }],
      },
    });
    const decisions = [];
    log.mockImplementation(() => decisions.push(process.exitCode));
    await audit();
    expect(log.mock.calls).toEqual([
      [
        "Performance",
        performance,
        "Accessibility",
        accessibility,
        "LCP",
        1,
        "CLS",
        2,
        "TBT",
        3,
        "SI",
        4,
        "FCP",
        5,
      ],
      ["Diagnostics", '{"observedTaskMs":12.3,"observedOver50":0}'],
    ]);
    expect(decisions[1]).toBe(exit);
    expect(process.exitCode).toBe(exit);
    expect(lighthouse).toHaveBeenCalledTimes(1);
    expect(kill).toHaveBeenCalledTimes(1);
  },
);

test("a slow run is retried in a fresh browser until one reaches the limit", async () => {
  const { log, audit } = run([0.7, 0.89, 0.9, 0.5]);
  await audit();
  expect(log.mock.calls.map((call) => call[1])).toEqual([0.7, 0.89, 0.9]);
  expect(process.exitCode).toBe(originalExit);
  expect(launch).toHaveBeenCalledTimes(3);
  expect(kill).toHaveBeenCalledTimes(3);
});

test("five slow runs fail before the last report", async () => {
  const { log, audit } = run(0.89, 1, {
    details: { items: [{ totalTaskTime: 1 }] },
  });
  const decisions = [];
  log.mockImplementation(
    (label) => label === "Diagnostics" && decisions.push(process.exitCode),
  );
  await audit();
  expect(lighthouse).toHaveBeenCalledTimes(5);
  expect(decisions).toEqual([...Array(4).fill(originalExit), 1]);
  expect(kill).toHaveBeenCalledTimes(5);
});

test("an accessibility miss after a slow run is never retried", async () => {
  const { audit } = run(0.7, 0.89);
  await audit();
  expect(lighthouse).toHaveBeenCalledTimes(1);
  expect(process.exitCode).toBe(1);
});

test("measurement errors propagate after cleanup", async () => {
  const { log, audit } = run();
  const failure = new Error("measurement");
  lighthouse.mockRejectedValue(failure);
  await expect(audit()).rejects.toBe(failure);
  expect(log).not.toHaveBeenCalled();
  expect(kill).toHaveBeenCalledTimes(1);
});

test.each([
  {},
  {
    get details() {
      throw Error("private");
    },
  },
])("unavailable diagnostics leave scores alone", async (data) => {
  const { log, audit } = run(1, 1, data);
  await audit();
  expect(log).toHaveBeenCalledTimes(1);
  expect(process.exitCode).toBe(originalExit);
  expect(kill).toHaveBeenCalledTimes(1);
});

test("a failed diagnostic write preserves failure and cleanup", async () => {
  const { log, audit } = run(0.7, 1, {
    details: { items: [{ totalTaskTime: 1 }] },
  });
  log.mockImplementation((label) => {
    if (label === "Diagnostics") throw Error("private");
  });
  await audit();
  expect(process.exitCode).toBe(1);
  expect(kill).toHaveBeenCalledTimes(5);
});

test("cleanup exceptions still propagate", async () => {
  const { audit } = run();
  const error = new Error("cleanup");
  kill.mockRejectedValue(error);
  await expect(audit()).rejects.toBe(error);
  expect(kill).toHaveBeenCalledTimes(1);
});

async function summary(tasks, items, traceEvents, method = "simulate") {
  const { extract } = await import("../../scripts/audit-diagnostics.mjs");
  return extract({
    lhr: {
      configSettings: {
        throttlingMethod: method,
        throttling: { cpuSlowdownMultiplier: 2 },
      },
      audits: {
        diagnostics: {
          details: {
            items: [{ totalTaskTime: Infinity, numTasksOver50ms: 0.5 }],
          },
        },
        "long-tasks": { details: { items: [], debugData: { tasks } } },
        "mainthread-work-breakdown": { details: { items } },
        metrics: {
          details: {
            items: [
              { observedNavigationStartTs: 100, observedTraceEndTs: 5000 },
            ],
          },
        },
      },
    },
    artifacts: { Trace: { traceEvents } },
  });
}

test("simulation uses all tasks and removes slowdown only from known work groups", async () => {
  const tasks = [...Array(20).fill({ duration: 50 }), { duration: 100 }];
  const rows = [
    { group: "styleLayout", duration: 12 },
    { group: "scriptEvaluation", duration: 22 },
    { group: "scriptParseCompile", duration: 6 },
    { group: "private", duration: 7 },
  ];
  expect(await summary(tasks, rows)).toEqual({
    simCount: 21,
    simMaxMs: 100,
    layoutMs: 6,
    evalMs: 11,
    compileMs: 3,
  });
  expect(await summary(tasks, rows, [], "provided")).toEqual({});
});

test("malformed and oversized sections are omitted", async () => {
  expect(
    await summary(
      [{ duration: 51 }, null],
      [{ group: "styleLayout", duration: "private" }],
    ),
  ).toEqual({});
  expect(
    await summary(
      Array(4097).fill({ duration: 50 }),
      Array(33).fill(null),
      Array(100001),
    ),
  ).toEqual({});
});

test("thread time belongs to the longest complete renderer task inside the window", async () => {
  const nav = { pid: 2, tid: 3, name: "navigationStart", ts: 100 };
  const main = {
    ...nav,
    name: "thread_name",
    args: { name: "CrRendererMain" },
  };
  const task = { ...nav, name: "RunTask", ph: "X", dur: 3000, tdur: 200 };
  const events = [
    nav,
    task,
    { ...task, dur: 2000, tdur: 1900 },
    { ...task, tid: 4, dur: 4000 },
    { ...task, ts: 99, dur: 4000 },
    { ...task, ts: 2000, dur: 4000 },
    { ...task, ph: "B", dur: 4000 },
  ];
  const trace = (...extra) => summary(null, null, [...events, ...extra]);
  expect(await trace()).toEqual({});
  expect(await trace(main, nav)).toEqual({});
  expect(await trace(main)).toEqual({ maxRunWallMs: 3, sameRunThreadMs: 0.2 });
  expect(await trace(main, { ...task, dur: 4000, tdur: -1 })).toEqual({
    maxRunWallMs: 4,
  });
});

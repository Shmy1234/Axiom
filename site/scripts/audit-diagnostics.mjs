const valid = (n) => Number.isFinite(n) && n >= 0 && n <= Number.MAX_SAFE_INTEGER;
const bounded = (items, limit) => Array.isArray(items) && items.length <= limit;

function simulated(audits, put) {
  const tasks = audits?.["long-tasks"]?.details?.debugData?.tasks;
  if (bounded(tasks, 4096)) {
    let max = 0;
    for (const task of tasks) {
      const duration = task?.duration;
      if (!valid(duration) || duration < 50) return;
      max = Math.max(max, duration);
    }
    put("simCount", tasks.length);
    if (max) put("simMaxMs", max);
  }
}

function breakdown(audits, settings, put) {
  const rows = audits?.["mainthread-work-breakdown"]?.details?.items;
  const multiplier = settings.throttling?.cpuSlowdownMultiplier;
  if (!bounded(rows, 32) || !valid(multiplier) || !multiplier) return;
  for (const [group, key] of [
    ["styleLayout", "layoutMs"],
    ["scriptEvaluation", "evalMs"],
    ["scriptParseCompile", "compileMs"],
  ]) {
    const matches = rows.filter((row) => row?.group === group);
    const duration = matches[0]?.duration;
    if (matches.length === 1 && valid(duration)) put(key, duration / multiplier);
  }
}

function renderer(events, metrics, put) {
  const start = metrics?.observedNavigationStartTs;
  const end = metrics?.observedTraceEndTs;
  if (!bounded(events, 100000) || !valid(start) || !valid(end) || end <= start) return;
  let nav;
  for (const event of events) {
    if (event?.name !== "navigationStart" || event.ts !== start) continue;
    if (nav) return;
    nav = event;
  }
  if (
    !Number.isSafeInteger(nav?.pid) ||
    !Number.isSafeInteger(nav.tid) ||
    nav.pid < 0 ||
    nav.tid < 0
  )
    return;
  let main = false;
  let longest = 0;
  let cpu;
  for (const event of events) {
    if (event?.pid !== nav.pid || event.tid !== nav.tid) continue;
    if (event.name === "thread_name" && event.args?.name === "CrRendererMain") main = true;
    if (event.name !== "RunTask" || event.ph !== "X") continue;
    const { ts, dur } = event;
    if (valid(ts) && ts >= start && valid(dur) && ts + dur <= end && dur > longest) {
      longest = dur;
      cpu = event.tdur;
    }
  }
  if (!main || !longest) return;
  put("maxRunWallMs", longest / 1000);
  if (valid(cpu) && cpu <= longest) put("sameRunThreadMs", cpu / 1000);
}

function firstItem(audit) {
  const items = audit?.details?.items;
  return bounded(items, 32) ? items[0] : undefined;
}

export function extract(result) {
  const out = {};
  const put = (key, n) => {
    if (valid(n)) out[key] = Math.round(n * 10) / 10;
  };
  const audits = result?.lhr?.audits;
  const settings = result?.lhr?.configSettings;
  const observed = firstItem(audits?.diagnostics);
  put("observedTaskMs", observed?.totalTaskTime);
  const count = observed?.numTasksOver50ms;
  if (Number.isSafeInteger(count)) put("observedOver50", count);
  if (settings?.throttlingMethod === "simulate") {
    simulated(audits, put);
    breakdown(audits, settings, put);
  }
  renderer(result?.artifacts?.Trace?.traceEvents, firstItem(audits?.metrics), put);
  return out;
}

export function reportDiagnostics(result) {
  try {
    const summary = extract(result);
    if (Object.keys(summary).length) console.log("Diagnostics", JSON.stringify(summary));
  } catch {
    return;
  }
}

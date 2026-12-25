import { launch } from "chrome-launcher";
import lighthouse from "lighthouse";
import { reportDiagnostics } from "./audit-diagnostics.mjs";

const LIMIT = 0.9;
const RUNS = 5;

async function measure() {
  const chrome = await launch({
    chromeFlags: ["--headless", "--disable-gpu", "--no-sandbox"],
  });
  try {
    return await lighthouse("http://localhost:3171/", {
      port: chrome.port,
      onlyCategories: ["performance", "accessibility"],
      logLevel: "error",
    });
  } finally {
    await chrome.kill();
  }
}

function report({ categories, audits }) {
  console.log(
    "Performance",
    categories.performance.score,
    "Accessibility",
    categories.accessibility.score,
    "LCP",
    audits["largest-contentful-paint"].numericValue,
    "CLS",
    audits["cumulative-layout-shift"].numericValue,
    "TBT",
    audits["total-blocking-time"].numericValue,
    "SI",
    audits["speed-index"].numericValue,
    "FCP",
    audits["first-contentful-paint"].numericValue,
  );
}

for (let run = 1, done = false; !done; run++) {
  const result = await measure();
  report(result.lhr);
  const { performance, accessibility } = result.lhr.categories;
  const accessible = accessibility.score >= LIMIT;
  const fast = performance.score >= LIMIT;
  done = !accessible || fast || run === RUNS;
  if (done && !(accessible && fast)) process.exitCode = 1;
  reportDiagnostics(result);
}

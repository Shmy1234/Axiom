import { launch } from "chrome-launcher";
import lighthouse from "lighthouse";
import { reportDiagnostics } from "./audit-diagnostics.mjs";
const chrome = await launch({
  chromeFlags: ["--headless", "--disable-gpu", "--no-sandbox"],
});
try {
  const result = await lighthouse("http://localhost:3171/", {
    port: chrome.port,
    onlyCategories: ["performance", "accessibility"],
    logLevel: "error",
  });
  const { performance, accessibility } = result.lhr.categories;
  console.log(
    "Performance",
    performance.score,
    "Accessibility",
    accessibility.score,
    "LCP",
    result.lhr.audits["largest-contentful-paint"].numericValue,
    "CLS",
    result.lhr.audits["cumulative-layout-shift"].numericValue,
    "TBT",
    result.lhr.audits["total-blocking-time"].numericValue,
    "SI",
    result.lhr.audits["speed-index"].numericValue,
    "FCP",
    result.lhr.audits["first-contentful-paint"].numericValue,
  );
  if (Math.min(performance.score, accessibility.score) < 0.9)
    process.exitCode = 1;
  reportDiagnostics(result);
} finally {
  await chrome.kill();
}

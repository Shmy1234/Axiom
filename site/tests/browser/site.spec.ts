import { test, expect, Page } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
import { examples } from "../../src/server/runs/model";
import { execFileSync } from "node:child_process";
async function check(page: Page) {
  await expect(page.locator("h1")).toBeVisible();
  expect.soft(await page.locator("h4, h5, h6").count(), page.url()).toBe(0);
  expect
    .soft(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
      page.url(),
    )
    .toBe(true);
  const results = await new AxeBuilder({ page }).analyze();
  expect
    .soft(
      results.violations
        .filter((v) => ["serious", "critical"].includes(v.impact || ""))
        .map((v) => [v.id, v.nodes[0].target]),
      page.url(),
    )
    .toEqual([]);
}
test("home, themes and public pages", async ({ page }) => {
  for (const [size, width, height] of [
    ["desktop", 1440, 960],
    ["phone", 390, 844],
  ] as const) {
    await page.setViewportSize({ width, height });
    for (const theme of ["light", "dark"] as const) {
      await page.emulateMedia({ colorScheme: theme, reducedMotion: "reduce" });
      await page.goto("/");
      await check(page);
      await expect(page.getByText("7 / 10", { exact: true })).toBeVisible();
      await page.screenshot({
        path: "docs/screenshots/home-" + size + "-" + theme + ".png",
        fullPage: true,
      });
    }
  }
  for (const path of [
    "sign-in",
    "sign-up",
    "terms",
    "privacy",
    "ai",
    "download",
  ]) {
    await page.goto("/" + path);
    await check(page);
  }
  await page.goto("/app");
  await expect(page).toHaveURL(/sign-in/);
});
test("deep link, replay, guest library and copilot cap", async ({ page }) => {
  await page.goto("/");
  await page.getByRole("button", { name: "Next case" }).click();
  await page.getByText("Open in demo").click();
  await expect(page).toHaveURL(new RegExp(examples[1]));
  await page.getByText("Reset", { exact: true }).click();
  await expect(page.getByText(/Step 1 of/)).toBeVisible();
  await page.getByRole("button", { name: "Next", exact: true }).click();
  await expect(page.getByText(/Step 2 of/)).toBeVisible();
  await page.keyboard.press("Control+j");
  const askDialog = page.getByRole("dialog", { name: "Ask AI" });
  await expect(askDialog).toBeVisible();
  await expect(askDialog.getByLabel("Experiment step")).toHaveValue("2");
  await askDialog.getByText("Explain step").click();
  await expect(askDialog.getByText(/Live AI is unavailable/)).toBeVisible();
  await expect(askDialog.getByText(/Source · .* · Step 2/)).toBeVisible();
  await page.keyboard.press("Escape");
  await page.keyboard.press("Control+k");
  await expect(page.getByPlaceholder("Find a page")).toBeVisible();
  await page.keyboard.press("Escape");
  const write = await page.request.post("/api/library", {
    data: { name: "bad", parent: null },
  });
  expect(write.status()).toBe(403);
  for (const path of [
    "",
    "/library",
    "/runs",
    "/run-replay",
    "/benchmark",
    "/held-out-results",
    "/settings",
    "/runs/" + examples[0],
    "/benchmark/" + examples[0],
    "/held-out-results/" + examples[1],
    "/run-replay/" + examples[2],
    "/ask",
  ]) {
    await page.goto("/app" + path);
    await check(page);
  }
  await page.locator("main").getByText("Explain step").click();
  await expect(
    page.locator("main").getByText(/Live AI is unavailable/),
  ).toBeVisible();
  await page.locator("main").getByText("Explain step").click();
  await expect(
    page.locator("main").getByText(/Daily limit reached/),
  ).toBeVisible();
  await page
    .locator("main")
    .getByText(/Source ·/)
    .first()
    .click();
  await expect(page).toHaveURL(/step=/);
  for (const [size, width, height] of [
    ["desktop", 1440, 960],
    ["phone", 390, 844],
  ] as const) {
    await page.setViewportSize({ width, height });
    for (const theme of ["light", "dark"] as const) {
      await page.emulateMedia({ colorScheme: theme, reducedMotion: "reduce" });
      await check(page);
      await page.screenshot({
        path: "docs/screenshots/replay-" + size + "-" + theme + ".png",
        fullPage: true,
      });
    }
  }
});
test("guest entry, sign-up, nested folders, rename, move, star and sign-in", async ({
  page,
}) => {
  await page.goto("/");
  await page.getByText("Try the demo").click();
  await expect(page.getByRole("heading", { name: "Dashboard" })).toBeVisible();
  await page.goto("/sign-up");
  const email = "field" + Date.now() + "@example.org";
  await page.getByLabel("Name", { exact: true }).fill("Researcher");
  await page.getByLabel("Email").fill(email);
  await page.getByLabel("Password").fill("Sample-password-17");
  await page.getByRole("button", { name: "Create account" }).click();
  await expect(page).toHaveURL(/app$/);
  await page.goto("/app/library");
  await page.getByText("Getting started", { exact: true }).first().click();
  await check(page);
  await page.getByLabel("Folder name").fill("Archive");
  await page.getByText("New folder").click();
  await expect(page.getByRole("link", { name: "Archive" })).toBeVisible();
  const archiveHref = await page
    .getByRole("link", { name: "Archive" })
    .getAttribute("href");
  const archiveId = archiveHref?.split(/[=/]/).at(-1) ?? "";
  expect(archiveId).toBeTruthy();
  const item = page.locator(".item").filter({ hasText: "Gompertz" }).first();
  await item.getByRole("button", { name: /Star/ }).click();
  await item.locator("summary").click();
  await item.getByLabel("Name", { exact: true }).fill("Field trial");
  await item
    .getByLabel("Move to")
    .selectOption({ label: "Getting started / Archive" });
  await item.getByText("Save", { exact: true }).click();
  await expect(page.getByText("Field trial")).toHaveCount(0);
  await page.getByRole("link", { name: "Archive" }).click();
  await expect(
    page.getByRole("button", { name: "Star Field trial" }),
  ).toHaveAttribute("aria-pressed", "true");
  await page.getByText("Sign out").first().click();
  await page.waitForURL("/");
  await page.goto("/sign-in");
  await page.getByLabel("Email").fill(email);
  await page.getByLabel("Password").fill("Sample-password-17");
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page).toHaveURL(/app$/);
  await page.getByText("Sign out").first().click();
  await page.waitForURL("/");
  await page.goto("/sign-up");
  const emailB = "other" + Date.now() + "@example.org";
  await page.getByLabel("Name", { exact: true }).fill("Colleague");
  await page.getByLabel("Email").fill(emailB);
  await page.getByLabel("Password").fill("Sample-password-19");
  await page.getByRole("button", { name: "Create account" }).click();
  await expect(page).toHaveURL(/app$/);
  await page.goto("/app/library");
  await expect(page.getByText("Archive")).toHaveCount(0);
  await expect(page.getByText("Field trial")).toHaveCount(0);
  const crossWrite = await page.request.post("/api/library", {
    data: { id: archiveId, name: "Stolen", parent: null, star: false },
  });
  expect(crossWrite.status()).toBe(400);
});
test("mobile Lighthouse", async () => {
  test.setTimeout(300000);
  execFileSync(process.execPath, ["scripts/audit.mjs"], { stdio: "inherit" });
});

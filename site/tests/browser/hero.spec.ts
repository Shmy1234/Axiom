import { expect, test } from "@playwright/test";

test.use({ javaScriptEnabled: false });

test("the hero heading and demo form precede the decorative sky", async ({
  page,
}) => {
  await page.goto("/");
  const hero = page.locator(".hero");
  const heading = hero.getByRole("heading", { level: 1 });
  const form = hero.locator("form").filter({
    has: page.getByRole("button", { name: "Try the demo", exact: true }),
  });
  const sky = hero.locator(".sky");
  await expect(heading).toBeVisible();
  await expect(form).toBeVisible();
  await expect(sky).toHaveCount(1);
  await expect(heading.or(form).or(sky).last()).toHaveClass(/\bsky\b/);
});

test("the text-free sky is independent of the hero web fonts", async ({
  page,
}) => {
  await page.goto("/");
  const sky = page.locator(".hero .sky");
  await expect(sky).toHaveAttribute("aria-hidden", "true");
  await expect(sky).toHaveText("");
  const heading = page.getByRole("heading", { level: 1 });
  const [family, display] = await heading.evaluate((element) => {
    const style = getComputedStyle(element);
    return [style.fontFamily, style.getPropertyValue("--display")].map(
      (value) => value.split(",")[0].trim().replace(/["']/g, ""),
    );
  });
  expect(display).toBeTruthy();
  expect(family).toBe(display);
  await expect(sky).toHaveCSS("font-family", "system-ui");
});

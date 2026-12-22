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

import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";

// Baseline checks that hold for any version of the app. AI-DLC adds one spec per
// user journey from docs/intent/vision.md (see aidlc/spaces/default/memory/project.md).

test("home page loads and lists events", async ({ page }) => {
  await page.goto("/");
  await expect(page).toHaveTitle(/event/i);
  await expect(page.getByRole("main")).toBeVisible();
});

test("no serious or critical accessibility violations on home", async ({ page }) => {
  await page.goto("/");
  const results = await new AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa", "wcag22aa"]).analyze();
  const blocking = results.violations.filter((v) => ["serious", "critical"].includes(v.impact ?? ""));
  expect(blocking, JSON.stringify(blocking.map((v) => v.id))).toEqual([]);
});

test("security headers are present", async ({ request }) => {
  const res = await request.get("/");
  const h = res.headers();
  expect(h["strict-transport-security"]).toBeTruthy();
  expect(h["x-content-type-options"]).toBe("nosniff");
  expect(h["content-security-policy"]).toBeTruthy();
});

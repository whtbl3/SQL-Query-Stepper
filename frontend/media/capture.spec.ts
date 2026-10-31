import { type Page, test } from "@playwright/test";

// Writes README media into docs/media: one screenshot per feature, and a recording of
// the steps playing (turned into a GIF by `make media`).
const out = "../docs/media";

async function example(page: Page, title: string) {
  await page.goto("/");
  await page
    .getByRole("button", { name: new RegExp(`^${title.replace(/[+]/g, "\\+")}`) })
    .first()
    .click();
  await page.locator(".result").waitFor();
}

async function step(page: Page, text: string, nth = 0) {
  const target = page.locator(".pipeline .step", { hasText: text }).nth(nth);
  // A folded group (spec 020) hides its steps: open the folded groups first.
  for (let i = 0; i < 5 && (await target.count()) === 0; i++) {
    const folded = page.locator(".folded-node button").first();
    if ((await folded.count()) === 0) break;
    await folded.click();
  }
  await target.click();
  await page.waitForTimeout(1200); // let the motion settle
}

async function shot(page: Page, name: string) {
  await page.mouse.move(0, 0);
  await page.screenshot({ path: `${out}/${name}.png` });
}

test("screenshots", async ({ page }) => {
  await example(page, "GROUP BY + HAVING");
  await step(page, "WHERE");
  await shot(page, "where");
  await step(page, "GROUP BY");
  await shot(page, "group-by");

  await example(page, "JOIN");
  await step(page, "JOIN");
  await shot(page, "join");

  await example(page, "Window");
  await step(page, "WINDOW");
  await page.locator(".window-table tbody tr").nth(2).click();
  await page.waitForTimeout(500);
  await shot(page, "window");

  await example(page, "Correlated subquery");
  await step(page, "EACH ROW");
  await shot(page, "correlated");

  await example(page, "UNION");
  await step(page, "UNION");
  await shot(page, "union");

  await example(page, "Recursive CTE");
  await step(page, "ITERATIONS");
  await page.locator(".round-strip button", { hasText: "2" }).first().click();
  await page.waitForTimeout(1200);
  await shot(page, "recursive");
});

test("playing", async ({ browser }) => {
  const context = await browser.newContext({
    viewport: { width: 1440, height: 860 },
    colorScheme: "dark",
    recordVideo: { dir: `${out}/video`, size: { width: 1440, height: 860 } },
  });
  const page = await context.newPage();
  await example(page, "GROUP BY + HAVING");
  await page.getByRole("button", { name: "Fast" }).click();
  await page.waitForTimeout(800);
  await page.getByRole("button", { name: "Play" }).click();
  await page.waitForTimeout(7 * 1500 + 1200);
  await context.close();
});

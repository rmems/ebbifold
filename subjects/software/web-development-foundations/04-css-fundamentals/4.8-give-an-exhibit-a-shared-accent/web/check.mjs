export default async function check(page, assert) {
  const heading = page.locator(".exhibit h2");
  for (const color of ["rgb(16, 78, 57)", "rgb(44, 20, 132)"]) {
    await page.locator(".exhibit").evaluate((node, value) => node.style.setProperty("--ink", value), color);
    assert.ok(await heading.evaluate((node, value) => { const s = getComputedStyle(node); return s.color === value && s.borderBottomColor === value && s.borderBottomWidth === "2px"; }, color), "Check the heading and its border after changing the shared token.");
  }
}

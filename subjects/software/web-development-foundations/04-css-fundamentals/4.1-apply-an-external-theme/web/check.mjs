export default async function check(page, assert) {
  const meetsObjective = await page.evaluate(() => getComputedStyle(document.querySelector("h1")).borderBottomWidth === "3px");
  assert.ok(meetsObjective, "Inspect the stylesheet link in the head and its file path.");
}

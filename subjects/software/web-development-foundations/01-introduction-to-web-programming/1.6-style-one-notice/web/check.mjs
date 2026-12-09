export default async function check(page, assert) {
  const meetsObjective = await page.evaluate(() => getComputedStyle(document.querySelector(".delayed")).borderLeftStyle === "solid" && parseFloat(getComputedStyle(document.querySelector(".delayed")).borderLeftWidth) >= 4 && parseFloat(getComputedStyle(document.querySelector(".ordinary")).borderLeftWidth) === 0);
  assert.ok(meetsObjective, "Inspect both paragraphs' class attributes before choosing a selector.");
}

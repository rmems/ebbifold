export default async function check(page, assert) {
  const meetsObjective = await page.evaluate(() => (() => { const a = getComputedStyle(document.querySelector(".caution")); const b = getComputedStyle(document.querySelector("#work p:last-child")); return a.borderLeftStyle === "solid" && parseFloat(a.borderLeftWidth) >= 4 && parseFloat(a.paddingLeft) >= 4 && parseFloat(b.borderLeftWidth) === 0; })());
  assert.ok(meetsObjective, "Identify the caution class. Then examine both border and the distance between border and text.");
}

export default async function check(page, assert) {
  const meetsObjective = await page.evaluate(() => Array.from(document.querySelectorAll("#work p"), p => Number(getComputedStyle(p).fontWeight) >= 600).join() === "true,false,true");
  assert.ok(meetsObjective, "Compare the class values of the three paragraphs.");
}

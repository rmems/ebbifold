export default async function check(page, assert) {
  const meetsObjective = await page.evaluate(() => document.title === "Lantern workshop" && document.querySelector("h1")?.textContent === document.title && !!document.querySelector("#work p"));
  assert.ok(meetsObjective, "Inspect the head and the body separately.");
}

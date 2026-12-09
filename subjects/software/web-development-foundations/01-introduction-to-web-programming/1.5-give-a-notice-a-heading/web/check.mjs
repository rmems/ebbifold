export default async function check(page, assert) {
  const meetsObjective = await page.evaluate(() => document.querySelector("#work > h1")?.textContent === "East entrance" && document.querySelector("#work > p")?.textContent.includes("dawn"));
  assert.ok(meetsObjective, "Look up the element currently wrapping the first line in the inspector.");
}

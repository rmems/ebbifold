export default async function check(page, assert) {
  const meetsObjective = await page.evaluate(() => document.querySelectorAll("#work p").length === 2 && document.querySelector("#work strong")?.textContent === "Closed" && document.querySelector("#work em")?.textContent === "Tuesday");
  assert.ok(meetsObjective, "Decide what is important and what would change the sentence's stress if spoken aloud.");
}

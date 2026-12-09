export default async function check(page, assert) {
  const meetsObjective = await page.evaluate(() => !!document.querySelector("article :is(h1,h2)") && document.querySelector("article time")?.dateTime === "2030-04-03" && !!document.querySelector("article p"));
  assert.ok(meetsObjective, "Choose which content still makes sense when copied out of this page.");
}

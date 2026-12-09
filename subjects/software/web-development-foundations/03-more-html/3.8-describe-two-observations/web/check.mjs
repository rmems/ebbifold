export default async function check(page, assert) {
  const cards = page.locator("article");
  assert.equal(await cards.count(), 2, "Mark up both complete observations as articles.");
  assert.equal(await cards.getByRole("heading", { level: 2 }).count(), 2);
  assert.deepEqual(await cards.locator("time").evaluateAll(ts => ts.map(t => t.dateTime)), ["2030-05-10", "2030-05-11"]);
}

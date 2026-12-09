export default async function check(page, assert) {
  const links = page.locator("nav a");
  for (const link of await links.all()) {
    const name = await link.innerText();
    await link.click();
    assert.equal(await page.locator(":target").innerText(), name, "Check the id for the " + name + " link.");
  }
  const ids = await page.locator("[id]").evaluateAll(nodes => nodes.map(n => n.id));
  assert.equal(new Set(ids).size, ids.length, "Each id must identify one element.");
}

export default async function check(page, assert) {
  const links = page.locator("nav a");
  assert.deepEqual((await links.evaluateAll(nodes => nodes.map(a => a.hash))).sort(), ["#garden", "#station"], "Connect both locations inside a navigation landmark.");
}

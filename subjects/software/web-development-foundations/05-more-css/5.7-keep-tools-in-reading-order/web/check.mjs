export default async function check(page, assert) {
  assert.equal(await page.locator(".tools").evaluate(n => getComputedStyle(n).display), "flex", "Use a flex row on the navigation group.");
  const positions = [];
  for (const name of ["Load", "Inspect", "Save"]) {
    await page.keyboard.press("Tab");
    assert.equal(await page.locator(":focus").innerText(), name);
    positions.push(await page.locator(":focus").boundingBox());
  }
  assert.ok(positions.every((p, i) => p.y === positions[0].y && (!i || p.x > positions[i-1].x)));
}

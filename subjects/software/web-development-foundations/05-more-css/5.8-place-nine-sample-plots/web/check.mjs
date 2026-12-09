export default async function check(page, assert) {
  const layout = page.locator(".plots");
  assert.equal(await layout.evaluate(n => getComputedStyle(n).display), "grid", "Give the sample container three grid tracks.");
  const cells = await layout.locator("span").evaluateAll(ns => ns.map(n => n.getBoundingClientRect().toJSON()));
  assert.ok(new Set(cells.map(p => p.x)).size === 3 && new Set(cells.map(p => p.y)).size === 3 && cells[1].x === cells[4].x && cells[4].x === cells[7].x && Math.abs(cells[0].width-cells[1].width) <= 1 && cells[1].x-cells[0].x > cells[0].width);
}

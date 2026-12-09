export default async function check(page, assert) {
  const grid = page.locator(".cards");
  assert.ok(await grid.evaluate(n => { const s = getComputedStyle(n); return s.display === "grid" && parseFloat(s.rowGap) >= 8 && parseFloat(s.columnGap) >= 8; }), "Use grid tracks and gaps on the cards container.");
  const [a, b, c, d] = await grid.locator("article").evaluateAll(nodes => nodes.map(n => n.getBoundingClientRect().toJSON()));
  assert.ok(a.x === c.x && b.x === d.x && a.y === b.y && c.y === d.y && b.x > a.x && c.y > a.y && Math.abs(a.width-b.width) <= 1);
}

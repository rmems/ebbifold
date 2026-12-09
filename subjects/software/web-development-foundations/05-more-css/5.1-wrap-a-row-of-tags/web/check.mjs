export default async function check(page, assert) {
  const row = page.locator(".tags");
  assert.ok(await row.evaluate(n => { const s = getComputedStyle(n); return s.display === "flex" && s.flexWrap === "wrap" && parseFloat(s.columnGap) >= 8; }), "Enable wrapping and give adjacent tags a measurable gap.");
  const tops = () => row.locator("span").evaluateAll(tags => tags.map(t => t.getBoundingClientRect().top));
  let positions = await tops();
  assert.ok(positions[0] === positions[1] && positions[2] > positions[0]);
  await row.evaluate(n => n.style.width = "360px");
  positions = await tops();
  assert.equal(new Set(positions).size, 1);
}

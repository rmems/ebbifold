export default async function check(page, assert) {
  for (const [width, rows] of [[320, 3], [800, 1]]) {
    await page.setViewportSize({ width, height: 650 });
    await page.reload();
    const ys = await page.locator("nav a").evaluateAll(ns => ns.map(n => n.getBoundingClientRect().top));
    assert.equal(new Set(ys).size, rows, "Check navigation rows at " + width + "px.");
    await page.getByRole("link", { name: "Start" }).focus();
    for (const name of ["Start", "Route", "Contact"]) {
      assert.equal(await page.locator(":focus").innerText(), name);
      await page.keyboard.press("Tab");
    }
  }
}

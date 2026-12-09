export default async function check(page, assert) {
  await page.keyboard.press("Tab");
  for (const expected of ["INPUT", "BUTTON"]) {
    const focused = page.locator(":focus");
    assert.ok(await focused.evaluate((node, tag) => { const style = getComputedStyle(node); return node.tagName === tag && style.outlineStyle === "solid" && parseFloat(style.outlineWidth) >= 3 && style.outlineColor === "rgb(19, 86, 118)"; }, expected), "Use a visible focus outline on both controls with the exercise color.");
    await page.keyboard.press("Tab");
  }
}

export default async function check(page, assert) {
  for (const [mode, expected] of [["no-preference", true], ["reduce", false]]) {
    await page.emulateMedia({ reducedMotion: mode });
    const state = page.locator(".active");
    assert.ok(await state.isVisible());
    const active = await state.evaluate(n => { const s = getComputedStyle(n); return s.animationName !== "none" && parseFloat(s.animationDuration) > 0; });
    assert.equal(active, expected, "Check computed animation under " + mode);
  }
}

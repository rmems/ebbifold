export default async function check(page, assert) {
  const originalUrl = page.url();
  await page.keyboard.press("Tab");
  assert.equal(await page.locator(":focus").getAttribute("id"), "dispatch");
  await page.keyboard.press("Space");
  assert.equal(await page.getByRole("status").innerText(), "Ready", "Listen for activation and update the status text.");
  assert.equal(page.url(), originalUrl);
}

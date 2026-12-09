export default async function check(page, assert) {
  const group = page.getByRole("group", { name: "First shift" });
  const select = group.getByRole("combobox", { name: "Station" });
  assert.equal(await select.count(), 1, "Provide both a named group and a labeled select.");
  assert.deepEqual(await select.locator("option").evaluateAll(opts => opts.map(o => o.value)), ["pond", "ridge", "yard"]);
  await select.focus();
  await page.keyboard.press("Home");
  await page.keyboard.press("ArrowDown");
  assert.equal(await select.inputValue(), "ridge");
}

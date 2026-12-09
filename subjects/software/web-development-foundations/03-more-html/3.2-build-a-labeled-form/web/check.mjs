export default async function check(page, assert) {
  const field = page.getByRole("textbox", { name: "Station", exact: true });
  assert.equal(await field.count(), 1, "Associate the visible Station label with its text field.");
  assert.ok(await field.evaluate(input => input.labels.length === 1 && input.required && !input.checkValidity()), "Test the empty field before filling it.");
  await page.keyboard.press("Tab");
  assert.ok(await field.evaluate(node => node === document.activeElement), "Make the field the first keyboard stop.");
  await page.keyboard.type("North");
  await page.keyboard.press("Tab");
  assert.equal(await page.locator(":focus").innerText(), "Save", "Place the native submit button after the field.");
  await Promise.all([page.waitForNavigation(), page.keyboard.press("Enter")]);
  assert.equal(new URL(page.url()).searchParams.get("station"), "North", "Check the form method and field name.");
}

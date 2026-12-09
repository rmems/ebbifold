export default async function check(page, assert) {
  await page.getByRole("link", { name: "Log" }).click();
  assert.equal(new URL(page.url()).hash, "#north", "Check the target id in the link destination.");
}

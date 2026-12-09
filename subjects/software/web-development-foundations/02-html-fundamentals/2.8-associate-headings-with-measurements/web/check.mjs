export default async function check(page, assert) {
  const headers = await page.getByRole("columnheader").allTextContents();
  assert.deepEqual(headers, ["Route", "Minutes"], "Identify both columns with table headers.");
  assert.equal(await page.locator("table tr:has(td)").count(), 2);
  assert.ok((await page.locator("caption").textContent({ timeout: 1800 }))?.trim());
}

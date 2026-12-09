// This check inspects the supplied demonstration. It does not grade the paper response.
export const observe = true;

export default async function check(page, assert) {
  const pageResponse = await page.reload();
  assert.equal(pageResponse.status(), 200);
  const missing = await page.request.get(new URL("missing-log.html", page.url()).href);
  assert.equal(missing.status(), 404);
}

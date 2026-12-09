export default async function check(page, assert) {
  const article = page.getByRole("article");
  assert.equal(await article.getByRole("heading", { level: 2 }).count(), 1, "Give the project an article with its own h2.");
  assert.equal(await article.locator("p").count(), 1);
  await article.getByRole("link", { name: /method/i }).press("Enter", { timeout: 1800 });
  assert.equal(new URL(page.url()).hash, "#method");
}

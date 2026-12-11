export default async function check(page, assert) {
  const marker = page.locator(".active");
  await page.emulateMedia({ reducedMotion: "reduce" });
  assert.ok(await marker.isVisible(), "Keep the Active marker visible under reduced motion.");
  assert.equal(await marker.evaluate(node => node.getAnimations().length), 0,
    "Suppress the marker's animation under reduced motion.");

  await marker.evaluate(node => {
    node.addEventListener("animationstart", event => {
      const running = node.getAnimations().some(animation =>
        animation instanceof CSSAnimation && animation.animationName === event.animationName &&
        animation.playState === "running" && animation.effect.getTiming().duration > 0);
      if (event.target === node && running) {
        node.dataset.markerAnimationStarted = "true";
      }
    });
  });
  await page.emulateMedia({ reducedMotion: "no-preference" });
  assert.ok(await marker.isVisible(), "Keep the Active marker visible in ordinary mode.");
  const started = await page.locator(".active[data-marker-animation-started=true]")
    .waitFor({ state: "attached", timeout: 2000 }).then(() => true, () => false);
  assert.ok(started, "Start a CSS animation on the marker with matching @keyframes in ordinary mode.");
}

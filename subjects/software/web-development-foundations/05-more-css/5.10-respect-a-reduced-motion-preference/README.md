# Respect a reduced-motion preference

CSS selectors, boxes and a way to open computed styles in developer tools. A brief movement can confirm a state change, while a person who requests reduced motion may need a still version. The underlying state text should remain available in either mode.

The reading for this objective is *Web Development Foundations*, zyBooks WGUD276v3, chapter 5, §5.10 (LAB: Animated answer (CSS)), chapter PDF p. 92. The printed activity heading anchors the subject. The exercise below is an original practice problem.

## Your attempt

Animate the supplied Active marker in ordinary mode. Suppress the animation when the browser emulates reduced motion. Keep the word Active visible in both modes. Predict the outcome on paper before editing or inspecting a result.

Open [starter.css](web/starter.css) in your editor. From the [course directory](../../README.md), follow the [first-session setup](../../first-session.md) and run `npm run preview`. Open [this lab on localhost](http://127.0.0.1:8027/05-more-css/5.10-respect-a-reduced-motion-preference/web/). Save edits and refresh the page.

<details>
<summary>First hint</summary>

Test the ordinary and reduced-motion media settings separately.

<details>
<summary>Second hint after another attempt</summary>

Inspect the computed animation name in each mode. Under reduced motion it should be none.

</details>
</details>

## Check and explain

Inspect the computed animation name in each mode. Under reduced motion it should be none. From the course directory run `npm test -- 5.10`. The untouched starter should fail this behavior check. The message identifies the next edit to investigate.

Which part of the status remains understandable after movement is suppressed? Write your explanation beside your dated prediction. If you used a hint, note which one.

<details>
<summary>Open a new variation on another day</summary>

Replace the marker with a new status and design a static cue that carries the same message. Make a new prediction and record the result before revisiting these hints.

</details>

OpenAI Codex (GPT-6.2 Astra), 2026-12-09, authored the example, prompts, starter and checks. The implementation, explanation and independent variation belong to the learner. [Chapter coverage](../README.md)

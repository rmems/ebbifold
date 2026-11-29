(function () {
  "use strict";

  const byId = (id) => document.getElementById(id);
  const controls = {
    function: byId("function-select"),
    method: byId("method-select"),
    count: byId("count-input"),
    countOutput: byId("count-output"),
    prediction: byId("prediction-select"),
    reveal: byId("reveal-button"),
  };
  const chart = byId("riemann-chart");
  let selectedRectangle = 0;
  let revealed = false;

  function currentResult(count = Number(controls.count.value)) {
    return RiemannMath.calculate(controls.function.value, 0, 1, count, controls.method.value);
  }

  function fmt(value) {
    if (Math.abs(value) < 0.00005) value = 0;
    return value.toFixed(4);
  }

  function svgElement(tag, attributes = {}) {
    const element = document.createElementNS("http://www.w3.org/2000/svg", tag);
    Object.entries(attributes).forEach(([name, value]) => element.setAttribute(name, String(value)));
    return element;
  }

  function renderChart(result) {
    const left = 64;
    const top = 28;
    const width = 720;
    const height = 328;
    const baseline = top + height;
    const y = (value) => baseline - value * height;
    chart.replaceChildren();

    const title = svgElement("title", { id: "chart-title" });
    title.textContent = "Function and Riemann rectangles";
    chart.append(title);
    const description = svgElement("desc", { id: "chart-desc" });
    description.textContent = `${result.count} ${result.method}-sample rectangles for the selected function. Select a rectangle to inspect it.`;
    chart.append(description);

    chart.append(
      svgElement("line", { x1: left, y1: baseline, x2: left + width, y2: baseline, class: "axis" }),
      svgElement("line", { x1: left, y1: top, x2: left, y2: baseline, class: "axis" }),
    );

    [0, 0.5, 1].forEach((value) => {
      const yy = y(value);
      chart.append(
        svgElement("line", { x1: left - 5, y1: yy, x2: left + width, y2: yy, class: "grid-line" }),
      );
      const label = svgElement("text", { x: left - 12, y: yy + 4, "text-anchor": "end", class: "axis-label" });
      label.textContent = fmt(value);
      chart.append(label);
    });
    [0, 0.5, 1].forEach((value) => {
      const xx = left + value * width;
      const label = svgElement("text", { x: xx, y: baseline + 24, "text-anchor": "middle", class: "axis-label" });
      label.textContent = fmt(value);
      chart.append(label);
    });

    result.rectangles.forEach((rectangle, index) => {
      const rect = svgElement("rect", {
        x: left + rectangle.left * width,
        y: y(rectangle.height),
        width: rectangle.width * width,
        height: rectangle.height * height,
        class: index === selectedRectangle ? "riemann-rectangle selected" : "riemann-rectangle",
        role: "button",
        tabindex: "0",
        "aria-label": `Rectangle ${index + 1}, interval ${fmt(rectangle.left)} to ${fmt(rectangle.right)}. Select to inspect.`,
      });
      rect.append(svgElement("title"));
      rect.lastChild.textContent = `Rectangle ${index + 1}: [${fmt(rectangle.left)}, ${fmt(rectangle.right)}]`;
      rect.addEventListener("click", () => selectRectangle(index));
      rect.addEventListener("keydown", (event) => {
        if (event.key === "Enter" || event.key === " ") {
          event.preventDefault();
          selectRectangle(index);
        }
      });
      chart.append(rect);
    });

    let pathData = "";
    for (let index = 0; index <= 100; index += 1) {
      const x = index / 100;
      const point = `${left + x * width},${y(result.evaluate(x))}`;
      pathData += `${index === 0 ? "M" : "L"}${point} `;
    }
    chart.append(svgElement("path", { d: pathData.trim(), class: "function-curve" }));

    const xLabel = svgElement("text", { x: left + width / 2, y: 418, "text-anchor": "middle", class: "axis-title" });
    xLabel.textContent = "x";
    const yLabel = svgElement("text", { x: 16, y: top + height / 2, transform: `rotate(-90 16 ${top + height / 2})`, "text-anchor": "middle", class: "axis-title" });
    yLabel.textContent = "f(x)";
    chart.append(xLabel, yLabel);
    describeRectangle(result.rectangles[selectedRectangle]);
  }

  function describeRectangle(rectangle) {
    byId("rectangle-title").textContent = `Rectangle ${rectangle.index + 1} of ${Number(controls.count.value)}`;
    byId("rectangle-details").textContent =
      `Interval [${fmt(rectangle.left)}, ${fmt(rectangle.right)}] · width Δx = ${fmt(rectangle.width)} · ` +
      `${controls.method.options[controls.method.selectedIndex].text} x* = ${fmt(rectangle.samplePoint)} · ` +
      `height f(x*) = ${fmt(rectangle.height)} · individual area = ${fmt(rectangle.area)} (one term in Σ f(xᵢ*) Δx).`;
  }

  function selectRectangle(index) {
    selectedRectangle = index;
    renderChart(currentResult());
  }

  function expectedPrediction(result) {
    if (Math.abs(result.signedError) < 1e-10) return "equal";
    return result.signedError > 0 ? "over" : "under";
  }

  function renderConvergence(result) {
    const counts = [1, 2, 4, 8, 16, 32, 64];
    const rows = byId("convergence-rows");
    rows.replaceChildren();
    counts.forEach((count) => {
      const item = RiemannMath.calculate(result.functionId, result.start, result.end, count, result.method);
      const row = document.createElement("tr");
      [count, fmt(item.estimate), fmt(item.absoluteError)].forEach((value) => {
        const cell = document.createElement("td");
        cell.textContent = String(value);
        row.append(cell);
      });
      rows.append(row);
    });
  }

  function reveal() {
    const result = currentResult();
    const prediction = controls.prediction.value;
    if (!prediction) return;
    revealed = true;
    byId("results").hidden = false;
    byId("estimate-result").textContent = fmt(result.estimate);
    byId("exact-result").textContent = `${result.exactLabel} (${fmt(result.exactArea)})`;
    byId("signed-error-result").textContent = fmt(result.signedError);
    byId("absolute-error-result").textContent = fmt(result.absoluteError);
    const feedback = byId("prediction-feedback");
    const actual = expectedPrediction(result);
    feedback.textContent = prediction === "unsure"
      ? `The estimate is an ${actual === "equal" ? "exact match" : `${actual}estimate`}.`
      : prediction === actual
        ? "Your prediction was correct."
        : `Not quite: this is an ${actual === "equal" ? "exact match" : `${actual}estimate`}.`;
    feedback.className = `feedback ${prediction === actual ? "correct" : "revealed"}`;
    renderConvergence(result);
  }

  function resetAnswer() {
    revealed = false;
    controls.prediction.value = "";
    controls.reveal.disabled = true;
    byId("results").hidden = true;
    byId("prediction-feedback").textContent = "";
    byId("prediction-feedback").className = "feedback";
    selectedRectangle = 0;
    renderChart(currentResult());
  }

  [controls.function, controls.method, controls.count].forEach((control) => {
    control.addEventListener("input", () => {
      controls.countOutput.value = controls.count.value;
      controls.countOutput.textContent = controls.count.value;
      resetAnswer();
    });
    control.addEventListener("change", () => {
      controls.countOutput.value = controls.count.value;
      controls.countOutput.textContent = controls.count.value;
      resetAnswer();
    });
  });
  controls.prediction.addEventListener("change", () => {
    controls.reveal.disabled = !controls.prediction.value || revealed;
  });
  controls.reveal.addEventListener("click", reveal);
  byId("export-svg").addEventListener("click", () => {
    const copy = chart.cloneNode(true);
    copy.setAttribute("xmlns", "http://www.w3.org/2000/svg");
    const source = new XMLSerializer().serializeToString(copy);
    const blob = new Blob([source], { type: "image/svg+xml;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = "riemann-sum-trace.svg";
    link.click();
    URL.revokeObjectURL(url);
  });

  controls.reveal.disabled = true;
  resetAnswer();
})();

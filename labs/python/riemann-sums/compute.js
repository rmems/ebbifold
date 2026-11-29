/* Calculation layer for the browser lab; rendering lives in app.js. */
(function (global) {
  "use strict";

  const functions = {
    square: {
      evaluate: (x) => x * x,
      integral: (a, b) => (b ** 3 - a ** 3) / 3,
      exactLabel: "1/3",
      behavior: "increasing",
    },
    "decreasing-line": {
      evaluate: (x) => 1 - x,
      integral: (a, b) => (b - a) - (b ** 2 - a ** 2) / 2,
      exactLabel: "1/2",
      behavior: "decreasing",
    },
  };

  function calculate(functionId, start, end, count, method) {
    const fn = functions[functionId];
    if (!fn) throw new RangeError("Unknown function.");
    if (!Number.isInteger(count) || count < 1 || count > 100) {
      throw new RangeError("Rectangle count must be between 1 and 100.");
    }
    if (!["left", "right", "midpoint"].includes(method)) {
      throw new RangeError("Unknown sample point.");
    }
    if (!Number.isFinite(start) || !Number.isFinite(end) || start >= end) {
      throw new RangeError("The interval must have finite, increasing bounds.");
    }

    const width = (end - start) / count;
    const rectangles = Array.from({ length: count }, (_, index) => {
      const left = start + index * width;
      const right = start + (index + 1) * width;
      const samplePoint = method === "left" ? left : method === "right" ? right : (left + right) / 2;
      const height = fn.evaluate(samplePoint);
      return {
        index,
        left,
        right,
        width,
        samplePoint,
        height,
        area: width * height,
      };
    });
    const estimate = rectangles.reduce((total, rectangle) => total + rectangle.area, 0);
    const exactArea = fn.integral(start, end);
    const signedError = estimate - exactArea;
    return {
      functionId,
      method,
      start,
      end,
      count,
      rectangles,
      estimate,
      exactArea,
      exactLabel: fn.exactLabel,
      signedError,
      absoluteError: Math.abs(signedError),
      behavior: fn.behavior,
      evaluate: fn.evaluate,
    };
  }

  global.RiemannMath = Object.freeze({ calculate, functions });
})(window);

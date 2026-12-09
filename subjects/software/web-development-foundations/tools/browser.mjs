// The preview uses the same static pages this runner opens in Chromium.
import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import { readdir } from "node:fs/promises";
import { once } from "node:events";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import { chromium } from "playwright";

const root = fileURLToPath(new URL("../", import.meta.url));
const [mode, selection] = process.argv.slice(2);
if (!["check", "verify"].includes(mode) || (mode === "check" && !selection)) {
  throw new Error("Use npm test -- 3.2 for a learner check or npm run verify for all scaffolds.");
}

async function sections() {
  const topics = [];
  const chapters = (await readdir(root)).filter(name => /^\d\d-/.test(name));
  for (const chapter of chapters) {
    for (const name of await readdir(path.join(root, chapter))) {
      const match = /^(\d+\.\d+)-/.exec(name);
      if (match && (!selection || [match[1], match[1].split(".")[0]].includes(selection))) {
        topics.push({ id: match[1], folder: [chapter, name].join("/") });
      }
    }
  }
  return topics.sort((a, b) => a.id.localeCompare(b.id, "en", { numeric: true }));
}

async function serve() {
  // Ask the OS for a free port; buffering is disabled so we can read it immediately.
  const child = spawn("python", ["-u", "-m", "http.server", "0", "--bind", "127.0.0.1"], {
    cwd: root, stdio: ["ignore", "pipe", "ignore"], windowsHide: true,
  });
  let output = "";
  return new Promise((resolve, reject) => {
    child.once("error", reject);
    child.once("exit", code => reject(new Error(`Preview stopped with code ${code}`)));
    child.stdout.on("data", chunk => {
      output += chunk;
      const match = /port (\d+)/.exec(output);
      if (match) resolve({ child, origin: `http://127.0.0.1:${match[1]}` });
    });
  });
}

const topics = await sections();
assert.ok(topics.length, `No section matches ${selection}. Use a chapter or section number.`);
const server = await serve();
let browser;
try {
  browser = await chromium.launch();
  for (const { id, folder } of topics) {
    const page = await browser.newPage({ viewport: { width: 960, height: 700 } });
    const errors = [];
    page.on("pageerror", error => errors.push(error.message));
    try {
      const response = await page.goto(`${server.origin}/${folder}/web/`);
      assert.equal(response.status(), 200, "The starter page must load.");
      assert.ok(await page.title(), "Give the page a browser tab title.");
      assert.equal(await page.locator("#work").count(), 1, "The starter needs its work area.");
      const contract = await import(pathToFileURL(path.join(root, folder, "web", "check.mjs")));
      assert.equal(typeof contract.default, "function");
      if (mode === "check" || contract.observe) await contract.default(page, assert);
      assert.deepEqual(errors, [], "Fix the first error in the browser console.");
      console.log(`${id} ${mode === "check" ? "passed" : "scaffold ready"}`);
    } catch (error) {
      console.error(`${id} ${error.message}`);
      process.exitCode = 1;
    } finally {
      await page.close();
    }
  }
} finally {
  try {
    await browser?.close();
  } finally {
    const exited = once(server.child, "exit");
    server.child.kill();
    await exited;
  }
}

"use strict";

const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const appPath = path.join(__dirname, "app.js");
const appSource = fs.readFileSync(appPath, "utf8");
const htmlSource = fs.readFileSync(path.join(__dirname, "index.html"), "utf8");
const queryConfig = JSON.parse(fs.readFileSync(path.join(__dirname, "../../config/query-config.json"), "utf8"));
const htmlIds = new Set(Array.from(htmlSource.matchAll(/\bid="([^"]+)"/g), (match) => match[1]));
const appIds = Array.from(appSource.matchAll(/document\.getElementById\("([^"]+)"\)/g), (match) => match[1]);

for (const id of appIds) {
  assert.ok(htmlIds.has(id), `app.js references missing DOM id: ${id}`);
}

class FakeElement {
  constructor() {
    this._textContent = "";
    Object.defineProperty(this, "textContent", {
      get: () => this._textContent,
      set: (value) => {
        if (this.failTextUpdate) throw new TypeError("simulated presentation failure");
        this._textContent = value;
      }
    });
    this.innerHTML = "";
    this.value = "";
    this.listeners = {};
    this.children = [];
    this.classes = new Set();
    this.classList = {
      add: (name) => this.classes.add(name),
      remove: (name) => this.classes.delete(name),
      toggle: (name, force) => {
        if (force) this.classes.add(name);
        else this.classes.delete(name);
      },
      contains: (name) => this.classes.has(name)
    };
  }
  addEventListener(name, callback) { this.listeners[name] = callback; }
  appendChild(child) {
    this.children.push(child);
    if (this.value === "" && child.value) this.value = child.value;
  }
  querySelector(selector) {
    if (selector === ".log-empty") return null;
    return this.childQueries && this.childQueries[selector] || new FakeElement();
  }
  scrollTop = 0;
}

async function boot(mode, options = {}) {
  const elements = new Map();
  const document = {
    addEventListener(name, callback) { if (name === "DOMContentLoaded") this.ready = callback; },
    getElementById(id) {
      if (!htmlIds.has(id)) return null;
      if (!elements.has(id)) elements.set(id, new FakeElement());
      return elements.get(id);
    },
    createElement() { return new FakeElement(); }
  };
  if (options.failModeNoteUpdate) elements.set("modeNote", Object.assign(new FakeElement(), { failTextUpdate: true }));
  const mockApi = {
    getScenarios: () => [{ id: "normal", label: "Normal" }],
    setScenario() {},
    setQueryConfig() {}
  };
  const context = {
    document,
    console,
    setTimeout: () => 1,
    clearTimeout() {},
    fetch: async () => ({ ok: true, status: 200, json: async () => queryConfig }),
    Date,
    Number,
    String,
    JSON,
    Math,
    window: {
      APP_CONFIG: { useMockApi: mode === "mock", queryConfigPath: "" },
      MockApiModule: { MockApiService: function () { return mockApi; } },
      IdpApiClientModule: {
        IdpApiClient: function (options) {
          this.isMockMode = () => options.useMockApi;
          this.getMockScenarios = () => mockApi.getScenarios();
          this.setMockScenario = () => {};
          this.setQueryConfig = () => {};
        }
      }
    }
  };
  vm.runInNewContext(appSource, context, { filename: appPath });
  document.ready();
  await new Promise((resolve) => setImmediate(resolve));
  return { elements, document };
}

(async () => {
for (const mode of ["mock", "live"]) {
  const { elements } = await boot(mode);
  const get = (id) => elements.get(id);
  assert.equal(get("modeBadge").textContent, mode === "mock" ? "DEMO MODE – MOCK API" : "LIVE API MODE");
  assert.equal(get("uploadStepTitle").textContent, mode === "mock" ? "Upload File (Simulated PUT)" : "Upload File (S3 PUT)");
  assert.equal(get("mockControlsCard").classList.contains("hidden"), mode === "live");
  assert.equal(get("uploadInstructionTitle").textContent, mode === "mock" ? "API Upload Instruction (Mocked)" : "S3 Upload Instruction (Live)");
  assert.equal(get("detailUrlRow").classList.contains("hidden"), mode === "live");
  assert.match(get("uploadStepDescription").textContent, mode === "mock" ? /simulated PUT/ : /S3 presigned URL/);
  assert.equal(get("documentTypeSelect").children.length, 9);
  assert.ok(get("queryConfigHint").textContent.includes("Loaded from config/query-config.json"), get("configNotice").textContent);
}

const failedPresentation = await boot("live", { failModeNoteUpdate: true });
assert.equal(failedPresentation.elements.get("documentTypeSelect").children.length, 9);
assert.match(failedPresentation.elements.get("queryConfigHint").textContent, /Loaded from config\/query-config\.json/);

process.stdout.write("Mock and Live UI initialization tests passed.\n");
})().catch((err) => {
  process.stderr.write((err.stack || String(err)) + "\n");
  process.exitCode = 1;
});

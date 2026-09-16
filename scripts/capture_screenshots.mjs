import { spawn } from "child_process";
import fs from "fs";
import path from "path";

const CHROME_PATH = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";
const PORT = 9222;
const SCREENSHOT_DIR = path.resolve("docs/screenshots");

fs.mkdirSync(SCREENSHOT_DIR, { recursive: true });

// 1. Get auth token
const loginRes = await fetch("http://127.0.0.1:8000/api/auth/login", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ email: "test@labverse.dev", password: "testpassword123" }),
});
const loginData = await loginRes.json();
const token = loginData.access_token;
console.log("Got auth token:", token ? "Yes" : "No");

// Get project
const projRes = await fetch("http://127.0.0.1:8000/api/projects/", {
  headers: { Authorization: `Bearer ${token}` }
});
const projs = await projRes.json();
const activeProject = projs[0] || { id: 2, title: "Deep Learning in Medical Genomics" };

// 2. Launch Chrome
const chrome = spawn(CHROME_PATH, [
  "--headless",
  `--remote-debugging-port=${PORT}`,
  "--disable-gpu",
  "--no-sandbox",
  "--window-size=1440,900"
]);

await new Promise((r) => setTimeout(r, 2000));

// 3. Connect CDP
const versionRes = await fetch(`http://127.0.0.1:${PORT}/json/version`);
const versionData = await versionRes.json();
const wsUrl = versionData.webSocketDebuggerUrl;
console.log("Connecting CDP to:", wsUrl);

const ws = new WebSocket(wsUrl);
await new Promise((resolve) => ws.onopen = resolve);

let id = 1;
const callbacks = new Map();
ws.onmessage = (event) => {
  const msg = JSON.parse(event.data);
  if (msg.id && callbacks.has(msg.id)) {
    callbacks.get(msg.id)(msg);
    callbacks.delete(msg.id);
  }
};

function send(method, params = {}, sessionId = null) {
  return new Promise((resolve) => {
    const msgId = id++;
    callbacks.set(msgId, resolve);
    const payload = { id: msgId, method, params };
    if (sessionId) payload.sessionId = sessionId;
    ws.send(JSON.stringify(payload));
  });
}

// Create new page target
const target = await send("Target.createTarget", { url: "http://localhost:5173/login" });
const targetId = target.result.targetId;
const session = await send("Target.attachToTarget", { targetId, flatten: true });
const sessionId = session.result.sessionId;

await send("Page.enable", {}, sessionId);
await send("Runtime.enable", {}, sessionId);
await send("Emulation.setDeviceMetricsOverride", {
  width: 1440,
  height: 900,
  deviceScaleFactor: 2,
  mobile: false
}, sessionId);

async function capture(urlPath, filename, setupFn = null, waitMs = 1500) {
  console.log(`Navigating to ${urlPath}...`);
  await send("Page.navigate", { url: `http://localhost:5173${urlPath}` }, sessionId);
  await new Promise((r) => setTimeout(r, waitMs));

  if (setupFn) {
    await setupFn();
    await new Promise((r) => setTimeout(r, 500));
  }

  const res = await send("Page.captureScreenshot", { format: "png" }, sessionId);
  const buffer = Buffer.from(res.result.data, "base64");
  const filePath = path.join(SCREENSHOT_DIR, filename);
  fs.writeFileSync(filePath, buffer);
  console.log(`Saved screenshot: ${filePath} (${buffer.length} bytes)`);
}

// Set auth in localStorage
await capture("/login", "00-login.png");

// Inject localStorage on the domain
await send("Runtime.evaluate", {
  expression: `
    localStorage.setItem("token", ${JSON.stringify(token)});
    localStorage.setItem("labverse_selected_project", ${JSON.stringify(JSON.stringify(activeProject))});
  `
}, sessionId);

// Capture logged-in pages
await capture("/projects", "01-projects.png", null, 2000);
await capture("/chat", "02-research-assistant.png", null, 2000);
await capture("/papers", "03-papers-library.png", null, 2000);
await capture("/insights", "04-research-insights.png", null, 2000);
await capture("/literature-review", "05-literature-review.png", null, 2000);
await capture("/research-gaps", "06-research-gaps.png", null, 2000);

// Capture Command Palette
await capture("/projects", "07-command-palette.png", async () => {
  await send("Runtime.evaluate", {
    expression: `window.dispatchEvent(new KeyboardEvent('keydown', { key: 'k', metaKey: true, bubbles: true }));`
  }, sessionId);
}, 1000);

ws.close();
chrome.kill();
console.log("Screenshots capture completed successfully!");
process.exit(0);

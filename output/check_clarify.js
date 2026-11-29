// 用 jsdom 在 Node 中加载真实前端，验证“问题不合法 → 澄清补全 → 重跑”交互。
const fs = require("fs");
const path = require("path");
const { JSDOM, VirtualConsole } = require("jsdom");

const ROOT = path.resolve(__dirname, "..");
const BASE = "http://127.0.0.1:8791";

async function api(pathname, payload) {
  const res = await fetch(BASE + pathname, {
    method: payload ? "POST" : "GET",
    headers: { "Content-Type": "application/json" },
    body: payload ? JSON.stringify(payload) : undefined,
  });
  return res.json();
}

const virtualConsole = new VirtualConsole();
virtualConsole.on("jsdomError", (e) => console.error("[jsdom]", e.message));

(async () => {
  const html = fs.readFileSync(path.join(ROOT, "web/index.html"), "utf8");
  const dom = new JSDOM(html, {
    url: BASE + "/#/workbench",
    runScripts: "outside-only",
    pretendToBeVisual: true,
    virtualConsole,
  });
  const { window } = dom;

  // 最小化浏览器能力桩
  const nodeFetch = globalThis.fetch;
  window.fetch = (url, opts) => {
    const target = String(url).startsWith("http") ? String(url) : BASE + String(url);
    return nodeFetch(target, opts);
  };
  window.AbortController = globalThis.AbortController;
  window.requestAnimationFrame = (cb) => setTimeout(() => cb(Date.now()), 16);
  window.cancelAnimationFrame = (id) => clearTimeout(id);
  const drawCtx = new Proxy({}, {
    get: (t, k) => (k === "canvas" ? { width: 600, height: 240 } : (k === "measureText" ? () => ({ width: 20 }) : () => {})),
    set: () => true,
  });
  window.HTMLCanvasElement.prototype.getContext = () => drawCtx;
  window.HTMLElement.prototype.scrollIntoView = () => {};

  const scripts = [
    "web/data/snapshot.js",
    "web/assets/js/core.js",
    "web/assets/js/charts.js",
    "web/assets/js/flow.js",
    "web/assets/js/views/overview.js",
    "web/assets/js/views/workbench.js",
    "web/assets/js/views/history.js",
    "web/assets/js/views/capability.js",
    "web/assets/js/views/skills.js",
    "web/assets/js/views/knowledge.js",
    "web/assets/js/views/memory.js",
    "web/assets/js/views/benchmark.js",
    "web/assets/js/views/admin.js",
    "web/assets/js/app.js",
  ];
  for (const file of scripts) {
    window.eval(fs.readFileSync(path.join(ROOT, file), "utf8"));
  }
  try {
    const r = await window.fetch("/api/bootstrap");
    console.log("raw fetch ok:", r.ok, r.status, (await r.text()).slice(0, 40));
  } catch (e) {
    console.log("raw fetch failed:", e && (e.stack || e.message));
  }
  try {
    const boot = await window.GIS.api.bootstrap(true);
    console.log("bootstrap ok, mode:", window.GIS.state.mode, "| keys:", Object.keys(boot).slice(0, 6).join(","));
  } catch (e) {
    console.log("bootstrap failed:", e && e.message, "| apiBase:", JSON.stringify(window.GIS.apiBase));
  }
  window.document.dispatchEvent(new window.Event("DOMContentLoaded"));

  const wait = (ms) => new Promise((r) => setTimeout(r, ms));
  const doc = window.document;

  // 等待应用初始化完成（渲染出任务台输入框）
  for (let i = 0; i < 100 && !doc.getElementById("askInput"); i += 1) await wait(60);
  if (!doc.getElementById("askInput")) throw new Error("任务台未渲染");

  console.log("mode:", window.GIS.state.mode, "| apiBase:", window.GIS.apiBase);
  console.log("runBtn disabled:", doc.getElementById("runBtn").disabled);
  // 填入不合法问题并运行
  const input = doc.getElementById("askInput");
  input.value = "帮我看看";
  input.dispatchEvent(new window.Event("input"));
  window.addEventListener("error", (e) => console.log("window error:", e.message));
  window.addEventListener("unhandledrejection", (e) => console.log("rejection:", e.reason && (e.reason.stack || e.reason.message)));
  window.GIS.renderRoute(true);
  await wait(400);
  doc.getElementById("askInput").value = "帮我看看";
  doc.getElementById("askInput").dispatchEvent(new window.Event("input"));
  doc.addEventListener("click", (e) => console.log("doc click:", e.target && e.target.id), true);
  doc.getElementById("runBtn").click();
  await wait(2000);
  console.log("after click, runOutput len:", doc.getElementById("runOutput").innerHTML.length);

  for (let i = 0; i < 150 && !doc.querySelector("[data-clarify-apply]"); i += 1) await wait(60);
  const applyBtn = doc.querySelector("[data-clarify-apply]");
  console.log("澄清卡片出现:", !!applyBtn);
  if (!applyBtn) {
    console.log("runOutput:", (doc.getElementById("runOutput") || {}).textContent?.slice(0, 400));
    process.exit(1);
  }

  const slots = [...doc.querySelectorAll("[id^='clarify_']")].map((el) => el.id);
  console.log("槽位输入框:", slots.join(", "));
  console.log("缺失标记数:", doc.querySelectorAll("[data-clarify-apply]").length);

  // 填写两个槽位后重跑
  doc.getElementById("clarify_object").value = "燃气设备";
  doc.getElementById("clarify_extent").value = "施工区 A001";
  doc.getElementById("clarify_metric").value = "数量";
  applyBtn.click();

  // 等待重跑完成（出现合法判定）
  let merged = "";
  for (let i = 0; i < 200; i += 1) {
    await wait(60);
    merged = doc.getElementById("askInput").value;
    const chip = [...doc.querySelectorAll("#runOutput .chip")].map((c) => c.textContent);
    if (chip.includes("合法")) break;
  }
  console.log("重跑后问题:", merged);
  const chips = [...doc.querySelectorAll("#runOutput .chip")].map((c) => c.textContent.trim());
  console.log("重跑后 chips:", chips.slice(0, 12).join(" | "));
  console.log("澄清卡片已移除:", !doc.querySelector("[data-clarify-apply]"));

  // 空槽位提交应被拦截
  input.value = "帮我看看";
  input.dispatchEvent(new window.Event("input"));
  doc.getElementById("runBtn").click();
  for (let i = 0; i < 150 && !doc.querySelector("[data-clarify-apply]"); i += 1) await wait(60);
  console.log("第二次 runOutput:", doc.getElementById("runOutput").textContent.slice(0, 120));
  const before = doc.getElementById("askInput").value;
  doc.querySelector("[data-clarify-apply]").click();
  await wait(500);
  console.log("空槽位未重跑:", doc.getElementById("askInput").value === before);

  // “补充信息”按钮应聚焦首个槽位
  doc.querySelector("[data-rerun]").click();
  await wait(300);
  console.log("聚焦到首个槽位:", doc.activeElement && doc.activeElement.id);
  process.exit(0);
})();

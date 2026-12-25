// SPDX-License-Identifier: GPL-3.0-or-later
(() => {
  "use strict";
  const $ = (selector) => document.querySelector(selector);
  const all = (selector) => [...document.querySelectorAll(selector)];
  let english = false;
  const t = (cn, en) => english ? en : cn;

  // All resources are relative to this page. No requests to a remote service.
  const player = $("#movie");
  const screen = $("#screen");
  if (new URLSearchParams(location.search).get("muted") === "1") player.muted = true;
  const jump = (e) => {
    if (!screen.showModal || !player.canPlayType("video/mp4") || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
    e.preventDefault();
    const anchor = e.currentTarget;
    const start = Number(anchor.dataset.time);
    screen.showModal();
    player.currentTime = start;
    player.play().catch(() => {
      if (screen.open) player.focus();
    });
  };
  all("[data-time]").forEach(a => a.addEventListener("click", jump));
  function closeFilm() {
    player.pause();
    screen.close();
  }
  $("#dismiss").addEventListener("click", closeFilm);
  screen.addEventListener("click", e => {
    if (e.target === screen) closeFilm();
  });
  screen.addEventListener("cancel", () => player.pause());
  screen.addEventListener("close", () => { if (!screen.open) player.pause(); });

  const split = $("#split");
  function setSplit() {
    const x = Number(split.value);
    $(".comparison").style.setProperty("--split", x + "%");
    $(".compare-tags span:first-child").style.visibility = x <= 23 ? "hidden" : "visible";
    $(".compare-tags span:last-child").style.visibility = x >= 77 ? "hidden" : "visible";
    split.setAttribute("aria-valuetext", t("旧照 " + x + "%", "Photograph " + x + "%"));
  }
  split.addEventListener("input", setSplit);
  setSplit();

  let variant = "shared";
  function showVariant(id) {
    const shared = id === "shared";
    variant = id;
    all("[data-variant]").forEach(button => button.setAttribute("aria-pressed", button.dataset.variant === id));
    $("#sphere-image").src = "media/" + id + ".webp";
    $("#sphere-image").alt = shared ? t("三个铜球共享一份网格", "Three copper spheres from a shared mesh")
      : t("三个铜球使用独立网格", "Three copper spheres with separate meshes");
    $("#face-count").textContent = shared ? "4,609" : "13,825";
    $("#file-size").textContent = shared ? "899,946 B" : "1,817,430 B";
    $("#reduction").textContent = shared ? "−50.48%" : t("基准", "Baseline");
  }
  all("[data-variant]").forEach(button => button.addEventListener("click", () => showVariant(button.dataset.variant)));

  const prompts = {
    "ai-blender-studio": [
      "检查本机资源，在独立目录生成网格共享小样，比较两份工程和渲染结果。保留可编辑文件。",
      "Check local resources. Generate the mesh-sharing demo in its own folder, compare the files and renders, and keep both editable examples.",
      "Blender 4.5 LTS · Python 3.11+ · Pillow · psutil"
    ],
    "blender-shot-review": [
      "只读检查 docs/media/wuchang-1871.mp4，应为 1280×720、24 fps、4,680 帧并有音轨。区分技术结果和还要观看确认的事项。",
      "Inspect docs/media/wuchang-1871.mp4 for 1280×720, 24 fps, 4,680 frames and audio. Report what still needs to be watched.",
      "Python 3.11+ · ffprobe"
    ],
    "historical-scene-research": [
      "根据网站旧影对照里的照片和文献，分级记录三层屋檐、顶层陈设和木梯级数的依据。不要把模型数字写成史实。",
      "Use the photograph and sources in the archive to classify the evidence for the three tiers, upper-floor furnishings and the stair count. Keep model choices separate from historical facts.",
      "Codex · 史料或图像",
      "Codex · Historical sources or images"
    ]
  };
  let currentSkill = "ai-blender-studio";
  function selectSkill(id) {
    currentSkill = id;
    const entry = prompts[id];
    all("[data-skill]").forEach(btn => btn.setAttribute("aria-pressed", btn.dataset.skill === id));
    $("#prompt").textContent = "$" + id + " " + entry[english ? 1 : 0];
    $("#requirement").textContent = english && entry[3] ? entry[3] : entry[2];
    $("#copy-status").textContent = "";
  }
  all("[data-skill]").forEach(btn => btn.addEventListener("click", () => selectSkill(btn.dataset.skill)));
  $("#copy").addEventListener("click", async () => {
    const text = $("#prompt").textContent;
    let ok = false;
    try {
      await navigator.clipboard.writeText(text);
      ok = true;
    } catch {
      const selection = window.getSelection();
      const range = document.createRange();
      range.selectNodeContents($("#prompt"));
      selection.removeAllRanges();
      selection.addRange(range);
      try { ok = document.execCommand("copy"); } catch { /* Leave selected for manual copy. */ }
      if (ok) selection.removeAllRanges();
    }
    if ($("#prompt").textContent === text) {
      $("#copy-status").textContent = ok ? t("已复制", "Copied") : t("已选中，请手动复制", "Selected. Copy manually.");
    }
  });

  const localized = all("[data-en]").map(el => [el, el.innerHTML]);
  const labels = all("[data-label-en]").map(el => [el, el.getAttribute("aria-label")]);
  const alts = all("[data-alt-en]").map(el => [el, el.alt]);
  $("#language").addEventListener("click", () => {
    english = !english;
    document.documentElement.lang = english ? "en" : "zh-Hans";
    document.title = t("1871：黄鹤楼下", "1871 · Beneath the Yellow Crane Tower") + " · AI Blender Studio";
    localized.forEach(([el, original]) => {
      if (english) el.textContent = el.dataset.en;
      else el.innerHTML = original;
    });
    labels.forEach(([el, original]) => el.setAttribute("aria-label", t(original, el.dataset.labelEn)));
    alts.forEach(([el, original]) => el.alt = t(original, el.dataset.altEn));
    $("#language").title = t("Switch to English", "切换到中文");
    $("#language").setAttribute("aria-label", $("#language").title);
    showVariant(variant);
    selectSkill(currentSkill);
    setSplit();
    updateNav();
  });

  const menu = all("nav a");
  const sections = menu.map(a => $(a.hash));
  function updateNav() {
    const y = $(".mast").offsetHeight + Math.min(innerHeight * .32, 220);
    let active = 0;
    sections.forEach((s, i) => { if (s.getBoundingClientRect().top <= y) active = i; });
    if (innerHeight + scrollY >= document.documentElement.scrollHeight - 4) active = menu.length - 1;
    menu.forEach((a, i) => {
      if (i === active) a.setAttribute("aria-current", "location");
      else a.removeAttribute("aria-current");
    });
  }
  window.addEventListener("scroll", updateNav, {passive: true});
  window.addEventListener("resize", updateNav);
  updateNav();
})();

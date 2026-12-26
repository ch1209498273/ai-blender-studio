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
  // Avoid competing with the film for bandwidth on slow connections.
  const later = all("img[data-later]");
  const reveal = el => {
    if (!el.dataset.later) return;
    el.src = el.dataset.later;
    delete el.dataset.later;
  };
  if (typeof IntersectionObserver !== "undefined") {
    const observer = new IntersectionObserver(entries=>{
      for (const entry of entries) if (entry.isIntersecting) {
        reveal(entry.target);
        observer.unobserve(entry.target);
      }
    }, {rootMargin:"-66px 0px 36px"});
    for (const img of later) observer.observe(img);
  } else later.forEach(reveal);

  const feedback = $("#play-status"), quality = $("#quality");
  const fullVideo = player.getAttribute("src"), liteVideo = quality.options[1].dataset.src;
  const liteEnabled = !!player.canPlayType('video/webm; codecs="vp9, opus"');
  if (!liteEnabled) $("#quality-box").hidden = true;
  function setSource(value) {
    const src = value === "360" && liteEnabled ? liteVideo : fullVideo;
    player.src = src;
    $("#video-source").href = src;
    quality.value = src === fullVideo ? "720" : "360";
  }
  if (new URLSearchParams(location.search).get("lite") === "1" && liteEnabled) setSource("360");
  function loading(failed=false) {
    if (!screen.open) return;
    feedback.textContent = failed ?
      t("视频连接中断，可在下方单独打开。","Video unavailable. Try the direct link below.") :
      liteEnabled && quality.value === "720" ?
        t("影片缓冲中… 网络慢时可在下方选择 360p","Buffering… Choose 360p below for slower connections.") :
        t("影片缓冲中…","Buffering the film…");
    feedback.hidden = false;
  }
  player.addEventListener("waiting", () => {if (!player.paused) loading();});
  player.addEventListener("error", () => loading(true));
  for (const event of ["playing","pause","ended"]) player.addEventListener(event,()=>{if (!player.error) feedback.hidden=true;});
  function startVideo() {
    loading();
    player.play().catch(error => {
      if (screen.open && error.name !== "AbortError") { loading(true); player.focus(); }
    });
  }
  quality.addEventListener("change",()=>{
    const play = !player.paused || !!player.error;
    const pos = player.currentTime;
    player.preload = "metadata";
    setSource(quality.value);
    player.currentTime = pos;
    if (play) startVideo();
  });
  const jump = (e) => {
    if (!screen.showModal || !player.canPlayType("video/mp4") || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
    e.preventDefault();
    const anchor = e.currentTarget;
    const start = Number(anchor.dataset.time);
    screen.showModal();
    player.currentTime = start;
    startVideo();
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
  screen.addEventListener("close", () => {
    if (screen.open) return;
    player.pause();
    // A closed screening should not keep competing with the rest of the page.
    player.preload = "none";
    player.load();
    feedback.hidden = true;
  });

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
    const sphere = $("#sphere-image");
    const source = "media/" + id + ".webp";
    if (sphere.dataset.later) sphere.dataset.later = source;
    else if (sphere.getAttribute("src")!==source) sphere.src = source;
    $("#sphere-image").alt = shared ? t("三个铜球共享一份网格", "Three copper spheres from a shared mesh")
      : t("三个铜球使用独立网格", "Three copper spheres with separate meshes");
    $("#face-count").textContent = shared ? "4,609" : "13,825";
    $("#file-size").textContent = shared ? "899,946 B" : "1,817,430 B";
    $("#reduction").textContent = shared ? "−50.48%" : t("基准", "Baseline");
  }
  all("[data-variant]").forEach(button => button.addEventListener("click", () => showVariant(button.dataset.variant)));

  const jobs = {
    "ai-blender-studio": {
      key:"scene", title:["检查我的 .blend","Audit my .blend"],
      needs:() => "Blender 4.5 LTS · Python 3.11+"
    },
    "blender-shot-review": {
      key:"shot", title:["审看我的镜头","Review my shot"],
      needs:own => own ? t("轨迹、帧序列或视频","Track, frames or video") : "Python 3.11+"
    },
    "historical-scene-research": {
      key:"history", title:["整理我的史料","Review my sources"],
      needs:own => own ? t("照片、来源或文献","Photos or sources") : t("内含史料练习","Includes an exercise")
    }
  };
  const skillButtons = all("[data-skill]");
  const sampleLabels = new Map(skillButtons.map(btn => {
    const label = btn.querySelector("strong");
    return [btn.dataset.skill, [label.textContent, label.dataset.en]];
  }));
  const selected = new URLSearchParams(location.search).get("task");
  const examples = $("#examples");
  if (selected || location.hash === "#use") examples.open = true;
  window.addEventListener("hashchange", () => {
    if (location.hash === "#use") examples.open = true;
  });
  $("#setup-copy").addEventListener("click", async () => {
    const target = $("#setup-text"), text = target.textContent;
    const copied = await StudioInstall.copy(text,target);
    if (target.textContent === text) $("#setup-status").textContent = copied ?
      t("已复制。把这句话发到创作项目里的 AI 对话。","Copied. Send this to your AI in the project folder.") :
      t("已选中安装请求，请手动复制。","Request selected. Copy it manually.");
  });
  const requested = Object.keys(jobs).find(key => jobs[key].key === selected);
  let own = !!requested, currentSkill = requested || "ai-blender-studio", installed = false, look = "dusk";
  function selectSkill(id) {
    currentSkill = id;
    skillButtons.forEach(btn => {
      const key = btn.dataset.skill;
      btn.setAttribute("aria-pressed", key === id);
      btn.querySelector("strong").textContent = own ? t(...jobs[key].title) : t(...sampleLabels.get(key));
    });
    all("[data-own]").forEach(b => b.setAttribute("aria-pressed", (b.dataset.own === "yes") === own));
    $("#own-help").hidden = !own;
    all("[data-installed]").forEach(b => b.setAttribute("aria-pressed", (b.dataset.installed === "yes") === installed));
    all("[data-look]").forEach(b => b.setAttribute("aria-pressed", b.dataset.look === look));
    $("#alley").hidden = own || id !== "ai-blender-studio";
    $("#prompt").textContent = StudioInstall.prompt(id,english,installed,look,own);
    $("#task").textContent = StudioInstall.prompt(id,english,true,look,own).slice(id.length+2);
    $("#prompt-summary").textContent = installed ? t("查看指令","View request") : t("查看安装与执行指令","View setup and request");
    $("#requirement").textContent = jobs[id].needs(own);
    $("#copy-label").textContent = installed ? t("复制指令","Copy request") : own ? t("复制安装与检查指令","Copy setup & task") : t("复制安装并试用指令","Copy setup & try");
    $("#copy-status").textContent = "";
    all("a[href^='try.html']").forEach(el=>el.href=english?"try.html?lang=en":"try.html");
    all("a[data-case]").forEach(el => {
      el.search = english ? "?lang=en" : "";
    });
  }
  function updateTaskLink() {
    if (!/^https?:$/.test(location.protocol)) return;
    const url = new URL(location.href);
    if (own) url.searchParams.set("task",jobs[currentSkill].key);
    else url.searchParams.delete("task");
    if (english) url.searchParams.set("lang","en");
    else url.searchParams.delete("lang");
    url.hash = "use";
    history.replaceState(null,"",url);
  }
  all("[data-own]").forEach(btn => btn.onclick = () => {
    own = btn.dataset.own === "yes";
    selectSkill(currentSkill);
    updateTaskLink();
  });
  skillButtons.forEach(btn => btn.onclick = () => {
    selectSkill(btn.dataset.skill);
    if (own) updateTaskLink();
    if (matchMedia("(max-width:930px)").matches) $(".command").scrollIntoView({block:"nearest"});
  });
  all("[data-installed]").forEach(b => b.onclick = () => {
    installed = b.dataset.installed === "yes";
    selectSkill(currentSkill);
  });
  all("[data-look]").forEach(b => b.onclick = () => {
    look = b.dataset.look;
    selectSkill(currentSkill);
  });
  $("#copy").addEventListener("click", async () => {
    const prompt = $("#prompt"), text = prompt.textContent;
    const ok = await StudioInstall.copy(text,prompt);
    if (prompt.textContent === text) $("#copy-status").textContent = ok ?
      (own ? t("已复制。发给 Codex 时附上路径或资料。","Copied. Include a file path or source in Codex.") :
        t("已复制。在 Codex 打开目标项目，粘贴并发送。","Copied. Paste and send in your Codex project.")) :
      t("已选中，请手动复制","Selected. Copy manually.");
  });
  const localized = all("[data-en]").map(el => [el, el.innerHTML]);
  const labels = all("[data-label-en]").map(el => [el, el.getAttribute("aria-label")]);
  const alts = all("[data-alt-en]").map(el => [el, el.alt]);
  selectSkill(currentSkill);
  $("#language").addEventListener("click", () => {
    const section = [$("#skills"), $("#shorts")].find(el => {
      const rect = el.getBoundingClientRect();
      return rect.top < innerHeight * .55 && rect.bottom > $(".mast").offsetHeight;
    });
    const before = section?.getBoundingClientRect().top;
    english = !english;
    $("#setup-status").textContent = "";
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
    // Translated paragraphs above the visible section can wrap onto extra lines.
    if (section) {
      window.scrollBy({top:section.getBoundingClientRect().top - before,behavior:"instant"});
    }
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
  if (new URLSearchParams(location.search).get("lang")==="en") $("#language").click();
})();

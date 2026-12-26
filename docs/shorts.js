// SPDX-License-Identifier: GPL-3.0-or-later
(() => {
  "use strict";
  const all = selector => [...document.querySelectorAll(selector)];
  const options = new URLSearchParams(location.search);
  const players = all("video");
  // Keep the tower film and the two shorts from playing over one another.
  for (const movie of players) {
    movie.addEventListener("play", () => {
      for (const other of players) if (other !== movie && !other.paused) other.pause();
    });
  }
  window.addEventListener("pagehide", () => players.forEach(movie => movie.pause()));

  function showControls(player) {
    player.querySelector("video").controls = true;
    player.querySelector(".short-start").hidden = true;
  }
  for (const player of all(".short-player")) {
    const video = player.querySelector("video");
    const button = player.querySelector(".short-start");
    const fallback = player.querySelector(".short-retry");
    if (options.get("muted") === "1") video.muted = true;
    if (!video.canPlayType("video/mp4")) {
      fallback.hidden = false;
      continue;
    }
    video.controls = false;
    button.hidden = false;
    button.addEventListener("click", () => {
      showControls(player);
      video.focus({preventScroll:true});
      video.play().catch(error => {
        if (error.name !== "AbortError") fallback.hidden = false;
      });
    });
    video.addEventListener("error", () => {
      showControls(player);
      fallback.hidden = false;
    });
    video.addEventListener("playing", () => { fallback.hidden = true; });
  }

  if (!document.body.classList.contains("short-film")) return;
  const $ = selector => document.querySelector(selector);
  const video = $(".viewer video");
  const landmarks = all(".cue-points button");
  const tools = $(".frame-tools");
  const back = $("#back-proof");
  function leaveStill() {
    video.controls = true;
    tools.hidden = true;
    $(".short-player").classList.remove("inspecting");
  }
  // Blender counts from frame 1. Seek to the centre of the encoded frame.
  let requested = null;
  function seek() {
    if (requested === null || video.readyState < 1) return;
    video.currentTime = (requested - 0.5) / 24;
    requested = null;
  }
  video.addEventListener("loadedmetadata", seek);
  function syncKeys() {
    const frame = Math.floor(video.currentTime * 24) + 1;
    if (!tools.hidden) $("#frame-readout").textContent = "F" + String(frame).padStart(3, "0");
    for (const key of landmarks) key.setAttribute("aria-pressed", video.paused && Number(key.dataset.locate) === frame);
  }
  video.addEventListener("play", () => { requested = null; leaveStill(); syncKeys(); });
  video.addEventListener("error", leaveStill);
  for (const event of ["pause", "seeked"]) video.addEventListener(event, syncKeys);
  function resume(fromStart) {
    requested = null;
    leaveStill();
    if (fromStart) video.currentTime = 0;
    video.focus({preventScroll:true});
    video.play().catch(() => { /* The native player is still available. */ });
  }
  $("#resume").onclick = () => resume(false);
  $("#restart").onclick = () => resume(true);
  video.addEventListener("click", () => { if (!tools.hidden) resume(false); });
  if (video.canPlayType("video/mp4")) {
    $(".cue-points").hidden = false;
    for (const link of all("[data-locate]")) {
      link.hidden = false;
      link.addEventListener("click", event => {
        if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
        video.pause();
        // Keep native controls from covering the reflected light while inspecting.
        $(".short-start").hidden = true;
        $(".short-player").classList.add("inspecting");
        video.controls = false;
        tools.hidden = false;
        $("#frame-readout").textContent = "…";
        requested = Number(link.dataset.locate);
        if (video.readyState) seek();
        else if (video.preload === "none" || video.error) {
          video.preload = "auto";
          video.load();
        }
        if (link.tagName === "A") {
          event.preventDefault();
          back.setAttribute("href", "#" + link.closest(".proof").id);
          $("#resume").focus({preventScroll:true});
          $(".viewer").scrollIntoView({block:"center"});
        }
      });
    }
  }
  back.addEventListener("click", () => {
    if (back.hash !== "#review") $(back.hash + " .highlight").focus({preventScroll:true});
  });
  for (const button of all(".highlight")) {
    button.hidden = false;
    button.addEventListener("click", () => {
      button.setAttribute("aria-pressed", button.closest(".proof").classList.toggle("marked"));
    });
  }

  const lang = $("#language");
  let english = options.get("lang") === "en";
  const text = all("[data-en]").map(el => [el,el.textContent]);
  const labels = all("[data-label-en]").map(el => [el,el.getAttribute("aria-label")]);
  const alts = all("[data-alt-en]").map(el => [el,el.alt]);
  const status = $("#brief-status");
  function translate() {
    document.documentElement.lang = english ? "en" : "zh-Hans";
    for (const [el,zh] of text) el.textContent = english ? el.dataset.en : zh;
    for (const [el,zh] of labels) el.setAttribute("aria-label",english ? el.dataset.labelEn : zh);
    for (const [el,zh] of alts) el.alt = english ? el.dataset.altEn : zh;
    for (const link of all("[data-route]")) link.search = english ? "?lang=en" : "";
    document.title = $("#short-title").textContent + (english ? " · From brief to film" : " · 从一句话到成片") + " · AI Blender Studio";
    lang.title = english ? "切换到中文" : "Switch to English";
    lang.setAttribute("aria-label",lang.title);
    status.textContent = "";
  }
  translate();
  lang.addEventListener("click", () => {
    const current = all(".proof, .short-next").find(el => {
      const rect = el.getBoundingClientRect();
      return rect.top < innerHeight * .45 && rect.bottom > $(".mast").offsetHeight;
    });
    const before = current?.getBoundingClientRect().top;
    english = !english;
    translate();
    if (current) window.scrollBy({top:current.getBoundingClientRect().top - before,behavior:"instant"});
    if (/^https?:$/.test(location.protocol)) {
      const url = new URL(location.href);
      if (english) url.searchParams.set("lang","en");
      else url.searchParams.delete("lang");
      history.replaceState(null,"",url);
    }
  });
  $("#copy-brief").hidden = false;
  $("#copy-brief").addEventListener("click", async () => {
    const quote = $("#brief"), words = quote.textContent;
    const ok = await StudioInstall.copy(words,quote);
    if (quote.textContent !== words) return;
    status.textContent = ok ?
      (english ? "Copied. Send it to your AI after setup." : "已复制。装好技能后，把这句发给 AI。") :
      (english ? "Brief selected. Copy it manually." : "已选中创意，请手动复制。");
  });
})();

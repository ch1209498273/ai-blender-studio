// SPDX-License-Identifier: GPL-3.0-or-later
(() => {
  "use strict";
  const $ = id => document.getElementById(id);
  const put = (id, value) => { $(id).textContent = value; };
  const strings = Array.from(document.querySelectorAll("[data-en]"), n => [n, n.textContent]);
  const video = $("local"), plot = $("plot"), demo = $("turn");
  let eased = false, tick;
  let en = new URLSearchParams(location.search).get("lang") === "en";
  let token = 0, mode, filename, data, url, report, problem, stamps = [], progress;
  const t = (cn, english) => en ? english : cn;
  const clock = seconds => {
    const cs = Math.round(seconds * 100);
    return Math.floor(cs / 6000) + ":" + (cs % 6000 / 100).toFixed(2).padStart(5,"0");
  };
  const ranges = items => items.length ? items.map(([a,b]) => a === b ? a : a + "–" + b).join(", ") : t("无","None");
  const entry = (parent, tag, value) => {
    const el = document.createElement(tag);
    el.textContent = value;
    parent.appendChild(el);
    return el;
  };
  function list(id, rows) {
    $(id).replaceChildren();
    for (const [label, value] of rows) {
      entry($(id), "dt", label);
      entry($(id), "dd", value);
    }
    return rows.map(([label,value]) => label + "  " + value).join("\n");
  }
  function result(text) {
    report = text;
    $("copy-report").disabled = !text;
    put("copied", "");
    $("manual").hidden = true;
  }
  function chart(track) {
    const {first,last,peaks,series,limits} = track;
    const x = n => 3 + (n-first)/(last-first)*634;
    const high = Math.max(peaks.turn_deg_s.value, limits.turn_deg_s, 25);
    const y = n => 207 - (n/high)*192;
    plot.replaceChildren();
    function shape(type, attrs) {
      const el = document.createElementNS("http://www.w3.org/2000/svg",type);
      for (const [name,value] of Object.entries(attrs)) el.setAttribute(name,value);
      plot.appendChild(el);
    }
    for (let i=0; i<=4; i++) shape("line", {class:"grid", x1:0, x2:640, y1:207-i*48, y2:207-i*48});
    const threshold = y(limits.turn_deg_s);
    shape("line",{class:"limit-line",x1:0,x2:640,y1:threshold,y2:threshold});
    // Preserve narrow peaks on a long track without adding a node per frame.
    const buckets = new Map();
    for (const item of series) {
      const key = Math.round(x(item.frame) * 2);
      if (!buckets.has(key) || buckets.get(key).turn_deg_s < item.turn_deg_s) buckets.set(key, item);
    }
    const points = [...buckets.values()].map(row => x(row.frame)+","+y(row.turn_deg_s)).join(" ");
    shape("polyline",{class:"graph-line",fill:"none",points:"3,"+y(series[0].turn_deg_s)+" "+points});
    const peak = peaks.turn_deg_s;
    shape("circle",{cx:x(peak.frame),cy:y(peak.value),r:5,fill:"#ffd294"});
    if (!filename) {
      shape("line",{id:"cursor",x1:3,x2:3,y1:5,y2:211,stroke:"#b3decb","stroke-width":2.5});
      cursor();
    }
    put("first", "F"+first);
    put("last", "F"+last);
    put("duration", ((last-first)/track.fps).toFixed(2)+" s");
  }
  function camera() {
    $("demo").hidden = !!filename;
    $("panel-camera").classList.toggle("example", !filename);
    if (!filename) {
      $("demo").classList.toggle("slow",eased);
      $("fast").setAttribute("aria-pressed", !eased);
      $("eased").setAttribute("aria-pressed",eased);
      playbackLabel();
    }
    const threshold = Number($("limit").value);
    const track = StudioReview.motion(data,threshold);
    const {first,fps,review,peaks} = track;
    const spans = review.turn_deg_s ?? [];
    const checks = [["turn_deg_s",t("转速","Turn"),"°/s"],["speed_m_s",t("位移速度","Speed")," m/s"],["lens_mm_s",t("变焦速度","Zoom")," mm/s"]];
    const next = checks.find(([key]) => review[key]);
    const selected = next ? review[next[0]] : [];
    chart(track);
    put("fps", fps+" fps");
    put("limit-value", threshold+"°/s");
    put("badge", next ? next[1]+t("需复看"," · Review") : t("未超提示线","Within thresholds"));
    $("badge").classList.toggle("clear", !next);
    const span = selected.length ? ranges([selected[0]]) : "";
    const title = next ? t("复看第 "+span+" 帧","Review frames "+span) : t("可以按原速复看","Play it at normal speed");
    put("finding", title);
    const alerts = checks.filter(([key])=>review[key]).map(([key,label,unit])=>label+" > "+track.limits[key]+unit+" · "+ranges(review[key]));
    const interval = n => ((n-first)/fps).toFixed(2);
    const detail = next ? (interval(selected[0][0])+"–"+interval(selected[0][1])+" s · "+
      (spans.length ? t("先看转身前后是否突然加速，再判断是否需要拉长转弯。","Watch the turn at normal speed before smoothing it.") :
      t("检查这段加速或变焦是否符合镜头意图。","Check whether the change of speed or zoom was intended."))) :
      t("仍需看实际画面，检查构图、遮挡和步频。","Watch the shot to check framing, obstructions and footsteps.");
    put("detail",detail);
    const stats = list("peaks", checks.map(([key,label,unit])=>[label+t("峰值"," peak"), peaks[key].value.toFixed(2)+unit+" · F"+peaks[key].frame]));
    const additional = alerts.length > 1 || selected.length > 1;
    const note = (filename ? "" : t("两次实渲同走 2.4 米、转过 24°。切换急转和缓转，观察左边的灯笼掠过镜头的速度。","Both Blender renders move 2.4 m and turn 24°. Switch versions and watch the lantern pass on the left. "))+
      t("虚线是可调的转速提示线。提示只帮助定位，不代表画面一定会让人眩晕。","The dashed line is adjustable. A flag is a viewing cue, not a verdict on comfort.");
    put("meaning",note+(additional ? "  "+alerts.join(" / ").slice(0,360)+(alerts.join(" / ").length>360?"…":"") : ""));
    result([$("file-title").textContent, title, detail, stats, ...alerts, note].join("\n"));
  }
  function images() {
    const ready = !progress;
    for (const control of $("range").elements) control.disabled = !ready;
    put("processing",ready ? "" : t("正在本机检查 ","Checking locally ")+progress);
    if (!ready) { put("summary",""); put("ranges",""); return; }
    const start = $("from").valueAsNumber, end = $("to").valueAsNumber;
    const check = StudioReview.sequence(data,start,end);
    const summary = t("帧范围 ","Frames ")+start+"–"+end+" · "+(check.format ?? t("未读到有效帧","No readable frames"));
    put("summary",summary);
    const rows = [
      [t("缺失","Missing"), ranges(check.missing)], [t("无法解码","Unreadable"),ranges(check.broken)],
      [t("尺寸变化","Dimensions changed"),ranges(check.changed)],
      [t("与上一帧相同","Identical to previous"),globalThis.crypto?.subtle ? ranges(check.same) : t("浏览器不支持校验","No checksum support")]
    ];
    result([summary,list("ranges", rows)].join("\n"));
  }
  function movie() {
    $("stamp").disabled = !Number.isFinite(video.duration);
    put("video-info", $("stamp").disabled ? t("读取视频中…","Reading video…") : video.videoWidth+" × "+video.videoHeight+" · "+clock(video.duration));
    put("video-time", clock(video.currentTime));
    $("notes").replaceChildren();
    for (const s of stamps) {
      const button = entry(entry($("notes"),"li",""),"button","↗ "+clock(s));
      button.onclick = () => { video.pause(); video.currentTime = s; };
    }
    result($("stamp").disabled ? "" : [filename,$("video-info").textContent,t("复看时间","Review times"), ...stamps.map(clock)].join("\n"));
  }
  function render() {
    $("error").hidden = !problem;
    $("drop").classList.toggle("review-error",!!problem);
    for (const id of ["camera","video","frames"]) $("panel-"+id).hidden = id !== mode || (problem && problem !== "range");
    put("file-title", mode === "frames" ? t("PNG 序列","PNG sequence") : filename || (eased ? t("雨巷练习 · 缓转","Lantern alley · Slow turn") : t("雨巷练习 · 急转","Lantern alley · Fast turn")));
    if (problem) {
      const messages = {
        track:t("没有读到连续的相机轨迹，请检查 JSON 字段、帧号和四元数。","Check JSON fields, consecutive frames and quaternions."),
        range:t("请填写从小到大的非负整数，范围不超过 100,000 帧。","Use an ordered non-negative integer range of up to 100,000 frames."),
        png:t("PNG 文件名需要以帧号结尾，例如 alley_001.png。","End each filename with a number, e.g. alley_001.png."),
        duplicate:t("选中了同帧号的多个文件，请每次只选一个镜头。","Duplicate frame numbers. Choose one shot at a time."),
        size:t("文件太大，请选用小于 24 MiB 的轨迹，或每帧小于 64 MiB、最多 3200 万像素的 PNG。","Use a track under 24 MiB, or PNGs under 64 MiB and 32 megapixels each."),
        video:t("浏览器打不开这段视频，请换用支持的编码，或让 Codex 用本地技能检查。","Unsupported or broken video. Try another codec or use the local skill."),
        invalid:t("请选择一段视频、一个相机 JSON，或同一镜头的 PNG 序列。","Choose one video, one track JSON or a numbered PNG sequence.")
      };
      put("error",messages[problem] || messages.invalid);
      result("");
      if (problem==="range") {put("summary","");put("ranges","");}
      return;
    }
    try {
      if (mode === "camera") camera();
      if (mode === "frames") images();
      if (mode === "video") movie();
    } catch (error) { problem = error.message; render(); }
  }
  function cursor() {
    if (filename || mode !== "camera") return;
    const frame = Math.max(1, Math.min(72, 1+Math.floor(demo.currentTime*24 + 0.0001)));
    $("seek").value = frame;
    put("now","F"+frame);
    const line = $("cursor");
    if (line) {
      const x = 3+(frame-1)/72*634;
      line.setAttribute("x1",x);
      line.setAttribute("x2",x);
    }
  }
  function playbackLabel() {
    put("play-demo",demo.paused ? t("▶ 播放","▶ Play") : t("Ⅱ 暂停","Ⅱ Pause"));
  }
  function step() {
    cursor();
    if (!demo.paused && !demo.ended) tick = requestAnimationFrame(step);
  }
  demo.onplay = () => { cancelAnimationFrame(tick); playbackLabel(); step(); };
  demo.onpause = () => { cancelAnimationFrame(tick); playbackLabel(); cursor(); };
  demo.onseeked = cursor;
  function showLoading() { $("turn-load").hidden = demo.readyState >= 3 || !!demo.error || demo.ended; }
  for (const event of ["loadeddata","waiting","canplay","playing","ended","seeked"]) demo.addEventListener(event,showLoading);
  showLoading();
  demo.onerror = () => { $("turn-load").hidden=true; $("unsupported").hidden=false; $("play-demo").disabled=true; };
  $("play-demo").onclick = async () => {
    if (!demo.paused) { demo.pause(); return; }
    if (demo.ended || demo.currentTime >= 71/24) demo.currentTime=0;
    try { await demo.play(); } catch { $("unsupported").hidden = false; }
  };
  $("seek").oninput = () => {
    demo.pause();
    demo.currentTime = ($("seek").valueAsNumber-1)/24;
    cursor();
  };
  for (const id of ["fast","eased"]) $(id).onclick = () => {
    eased = id === "eased";
    data = StudioReview.sample(eased);
    render();
  };
  function begin(kind, name) {
    ++token;
    demo.pause();
    video.onloadedmetadata = video.onerror = null;
    if (url) {
      video.pause();
      video.removeAttribute("src");
      video.load();
      URL.revokeObjectURL(url);
      url = null;
    }
    stamps = [];
    mode = kind;
    filename = name;
    setup();
    problem = progress = null;
    data = null;
    $("files").value = "";
    result("");
    return token;
  }
  function reset() {
    begin("camera","");
    eased = false;
    if (demo.readyState) demo.currentTime = 0;
    data = StudioReview.sample();
    $("limit").value = 20;
    render();
  }
  async function readPNG(file) {
    if (file.size > 64*1024*1024) throw Error("size");
    const buf = await file.arrayBuffer();
    const sig = [137,80,78,71,13,10,26,10];
    if (buf.byteLength < 33 || sig.some((b,i) => new Uint8Array(buf)[i] !== b)) return null;
    const view = new DataView(buf);
    if (view.getUint32(16)*view.getUint32(20) > 32000000) throw Error("size");
    let image;
    try {image = await createImageBitmap(file);} catch {return null;}
    const size = image.width + " × " + image.height;
    image.close();
    const hash = await globalThis.crypto?.subtle?.digest("SHA-256",buf);
    return {size,digest:hash && new Uint8Array(hash).join(",")};
  }
  async function choose(files) {
    if (!files.length) return;
    const file = files[0];
    const id = begin("pending",file.name);
    render();
    try {
      if (files.length===1 && /\.json$/i.test(file.name)) {
        if (file.size>24*1024*1024) throw Error("size");
        const text = await file.text();
        if (id!==token) return;
        mode = "camera";
        try { data = JSON.parse(text); } catch {throw Error("track");}
      } else if (files.length===1 && /\.(mp4|mov|webm|m4v)$/i.test(file.name)) {
        mode = "video";
        url = URL.createObjectURL(file);
        video.onloadedmetadata = () => { if (id===token) render(); };
        video.onerror = () => { if (id===token) {problem="video";render();} };
        video.src = url;
      } else if (files.every(item => /\.png$/i.test(item.name))) {
        const {map,numbers} = StudioReview.indexFrames(files);
        mode = "frames";
        data = new Map();
        $("from").value = numbers[0];
        $("to").value = numbers[numbers.length-1];
        for (const n of numbers) {
          progress = (data.size+1)+" / "+numbers.length;
          if (data.size%8===0) render();
          const decoded = await readPNG(map.get(n));
          if (id!==token) return;
          data.set(n,decoded);
        }
        progress = null;
      } else throw Error("invalid");
    } catch (error) {
      if (id!==token) return;
      problem = error.message;
    }
    render();
  }
  function setup() {
    // Keep file names and file contents out of copied setup instructions.
    const own = !!filename;
    put("request",StudioInstall.prompt("blender-shot-review",en,false,"dusk",own));
    put("setup-help",own ?
      t("把指令和本地文件路径一起发给 Codex。只安装当前项目缺少的技能，复制内容不含文件名或文件。","Send the request and your local path to Codex. Only missing project skills are added. No file names or files are copied.") :
      t("复制下方指令发给 Codex。它会在当前项目安装技能并试跑，不改全局设置。","Paste the request into Codex to add project skills and run an example. No system-wide changes."));
    put("install",own ? t("复制安装与审片指令","Copy setup & review") : t("复制安装并试用指令","Copy Codex setup"));
    put("installed","");
  }
  function language() {
    document.documentElement.lang = t("zh-Hans","en");
    document.title = t("镜头体检","Check your shot")+" · AI Blender Studio";
    $("language").setAttribute("aria-label",t("Switch to English","切换到中文"));
    for (const [node,cn] of strings) node.textContent = t(cn,node.dataset.en);
    document.querySelectorAll('a[href^="index.html"]').forEach(link => {
      const hash = link.hash;
      link.setAttribute("href","index.html"+(en?"?lang=en":"")+hash);
    });
    setup();
    render();
  }
  $("language").onclick = () => { en = !en; language(); };
  $("choose").onclick = () => $("files").click();
  $("files").onchange = event => choose(Array.from(event.target.files));
  $("reset").onclick = reset;
  $("limit").oninput = render;
  $("range").onsubmit = event => {event.preventDefault(); problem = null;render();};
  video.ontimeupdate = () => put("video-time",clock(video.currentTime));
  $("stamp").onclick = () => {
    if (!stamps.includes(video.currentTime)) stamps.push(video.currentTime);
    movie();
  };
  $("install").onclick = async () => {
    const text = $("request").textContent;
    const ok = await StudioInstall.copy(text,$("request"));
    if (text !== $("request").textContent) return;
    put("installed",!ok ? t("已选中，请手动复制指令","Selected. Copy the request manually.") :
      filename ? t("已复制。发给 Codex 时附上路径。","Copied. Include the path in Codex.") :
        t("已复制，请粘贴到 Codex 项目","Copied. Paste into your Codex project."));
  };
  $("copy-report").onclick = async () => {
    const ok = await StudioInstall.copy(report);
    put("copied",ok?t("已复制","Copied"):t("请复制下方结果","Copy the results below"));
    if (!ok) { $("manual").hidden=false; $("manual").value=report; $("manual").select(); }
  };
  window.addEventListener("dragover",e=>{ e.preventDefault();document.body.classList.add("dragging"); });
  window.addEventListener("dragleave",e=>{ if (!e.relatedTarget) document.body.classList.remove("dragging"); });
  window.addEventListener("drop",e=>{ e.preventDefault();document.body.classList.remove("dragging");choose(Array.from(e.dataTransfer.files)); });
  reset();
  language();
})();

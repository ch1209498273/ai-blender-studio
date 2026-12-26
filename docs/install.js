// SPDX-License-Identifier: GPL-3.0-or-later
const StudioInstall = (() => {
  "use strict";
  const repo = "https://github.com/ch1209498273/ai-blender-studio";
  const url = repo + "/releases/download/v0.2.1/ai-blender-studio-skills.zip";
  const tasks = {
    "ai-blender-studio": [
      "生成一份黄昏雨巷，给我可编辑 .blend 和实渲图。已有作品不要覆盖。没有 Blender 时先检查环境并告诉我缺什么。",
      "Create a dusk lantern alley. Show the actual render and editable .blend. Keep existing work. If Blender is unavailable, check the environment and tell me what is missing."
    ],
    "blender-shot-review": [
      "现在运行内置相机练习，给出需要复看的帧号和原因。之后我会换成自己的镜头。",
      "Run the built-in camera exercise now. Tell me which frames need review and why. I will bring my own shot next."
    ],
    "historical-scene-research": [
      "请用随附的黄鹤楼练习，区分主檐、顶层陈设和木梯级数的证据等级，列出一页台账。",
      "Use the included tower exercise to classify the evidence for the eaves, upper-floor furniture and stair count. Give me a compact ledger."
    ]
  };
  const projects = {
    "ai-blender-studio": [
      "只读检查我指定的 .blend，找缺失依赖、重复网格和资源瓶颈。按影响列出最值得先处理的问题和依据。保留原文件，不启动渲染。缺路径时先问我。",
      "Audit my specified .blend for missing dependencies, duplicate meshes and resource bottlenecks. Rank the findings and show evidence. Do not modify the original or render. Ask for the path if missing."
    ],
    "blender-shot-review": [
      "检查我指定的相机 JSON、PNG 序列或视频，给出优先复看的帧号或时间点和理由。只报告文件能证明的问题。缺路径或计划帧范围时先问我，别用示例代替。",
      "Review my camera JSON, numbered PNGs or video. Give priority frames or timestamps and reasons based on the supplied files. Ask for missing paths or the planned frame range. Do not substitute the demo."
    ],
    "historical-scene-research": [
      "按我提供的题材、旧照或史料，列一页复原台账。逐项区分有直接证据、间接推定、艺术补全，标出来源与未知处，建议两个验证机位。没收到材料就先问我。",
      "Use my subject, photographs or sources to make a one-page reconstruction ledger. Separate direct evidence, inference and artistic choices. Cite sources, flag unknowns and suggest two views to verify. Ask if the materials are missing."
    ]
  };
  function prompt(id, english, installed, look = "dusk", own = false) {
    let task = (own ? projects : tasks)[id][english ? 1 : 0];
    if (!own && id === "ai-blender-studio" && look === "day") task = task.replace("黄昏雨巷","日景雨巷（使用 --look day）").replace("a dusk lantern alley","a daylight lantern alley (use --look day)");
    if (installed) return "$" + id + " " + task;
    const path = ".agents/skills/" + id + "/SKILL.md";
    return english ?
      "In this project only, add the three Codex skills from " + url + " . Unzip to a temporary directory. Check the files, then run start.py --install with this project path and --guide. Preserve existing files. Read " + path + " and use it immediately. " + task :
      "请从 " + url + " 下载技能包，解压到临时目录并检查文件。用 start.py --install 加当前项目路径和 --guide 安装到项目。保留已有文件，不装到全局。马上读取 " + path + " 并照它执行。" + task;
  }
  async function copy(text, target) {
    try {
      await navigator.clipboard.writeText(text);
      return true;
    } catch {
      if (!target) return false;
      const panel = target.closest("details");
      if (panel) panel.open = true;
      const range = document.createRange();
      range.selectNodeContents(target);
      const sel = window.getSelection();
      sel.removeAllRanges();
      sel.addRange(range);
      try {
        if (document.execCommand("copy")) {
          sel.removeAllRanges();
          return true;
        }
      } catch { /* Leave selected for manual copy. */ }
      return false;
    }
  }
  return {prompt, copy, url};
})();

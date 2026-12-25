// SPDX-License-Identifier: GPL-3.0-or-later
const StudioInstall = (() => {
  "use strict";
  const repo = "https://github.com/ch1209498273/ai-blender-studio";
  const url = repo + "/releases/download/v0.1.1/ai-blender-studio-skills.zip";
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
  function prompt(id, english, installed, look = "dusk") {
    let task = tasks[id][english ? 1 : 0];
    if (id === "ai-blender-studio" && look === "day") task = task.replace("黄昏雨巷","日景雨巷（使用 --look day）").replace("a dusk lantern alley","a daylight lantern alley (use --look day)");
    if (installed) return "$" + id + " " + task;
    const path = ".agents/skills/" + id + "/SKILL.md";
    return english ?
      "In this project only, add the three Codex skills from " + url + " . Extract to a temporary folder, check the contents, and copy only missing skill folders under .agents/skills. Keep existing files. Read " + path + " and use it immediately. " + task :
      "请从 " + url + " 下载技能包，解压到临时目录检查，只将缺少的三个技能目录复制到当前项目的 .agents/skills，不覆盖、不装到全局。马上读取 " + path + " 并照它执行。" + task;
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

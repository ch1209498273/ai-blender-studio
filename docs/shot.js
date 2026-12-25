// SPDX-License-Identifier: GPL-3.0-or-later
// Equivalent to review.py for the compact wxyz trajectory format.
const StudioReview = (() => {
  "use strict";
  function sample(eased = false) {
    return {
      fps: 24, quaternion: "wxyz", units_m: 1,
      frames: Array.from({length: 73}, (_, i) => {
        const span = eased ? 66 : 12;
        const t = Math.min(1, Math.max(0, (i - 36.5) / span + .5));
        const half = Math.PI / 180 * 12 * t * t * (3 - 2 * t);
        return {frame: i + 1, position: [0, i / 30, 1.6], rotation: [Math.cos(half), 0, 0, Math.sin(half)], lens: 30};
      })
    };
  }
  function ranges(numbers) {
    const result = [];
    for (const n of numbers) {
      const tail = result[result.length - 1];
      if (tail && tail[1] + 1 === n) tail[1] = n;
      else result.push([n, n]);
    }
    return result;
  }
  function motion(data, turn = 20) {
    const required = condition => { if (!condition) throw Error("track"); };
    const points = (v, size) => Array.isArray(v) && v.length === size && v.every(Number.isFinite);
    const rows = data?.frames, fps = data?.fps, scale = data?.units_m ?? 1;
    required(Array.isArray(rows) && rows.length > 1 && rows.length <= 100000 &&
      Number.isFinite(fps) && fps > 0 && Number.isFinite(scale) && scale > 0 &&
      (data.quaternion === undefined || data.quaternion === "wxyz") && Number.isFinite(turn) && turn > 0);
    const series = [], peaks = {}, review = {};
    const limits = {turn_deg_s: turn, speed_m_s: 2.2, lens_mm_s: 6};
    let previous;
    for (const row of rows) {
      required(row && Number.isSafeInteger(row.frame) && points(row.position, 3) &&
        points(row.rotation, 4) && Number.isFinite(row.lens) && row.lens > 0);
      const norm = Math.hypot(...row.rotation);
      required(Number.isFinite(norm) && norm > 1e-9);
      const q = row.rotation.map(x => x / norm);
      if (previous) {
        required(row.frame === previous.frame + 1);
        const dot = Math.min(1, Math.abs(q.reduce((s, a, i) => s + a * previous.q[i], 0)));
        const values = {
          turn_deg_s: 2 * Math.acos(dot) * 180 / Math.PI * fps,
          speed_m_s: Math.hypot(...row.position.map((x, i) => x - previous.position[i])) * scale * fps,
          lens_mm_s: Math.abs(row.lens - previous.lens) * fps
        };
        series.push({frame:row.frame, ...values});
        for (const [key, value] of Object.entries(values)) {
          required(Number.isFinite(value));
          if (!peaks[key] || peaks[key].value < value) peaks[key] = {value, frame: row.frame};
          if (value > limits[key] + .000001) (review[key] ??= []).push(row.frame);
        }
      }
      previous = {...row, q};
    }
    for (const key of Object.keys(review)) review[key] = ranges(review[key]);
    return {first:rows[0].frame, last:rows[rows.length - 1].frame, fps, peaks, review, series, limits};
  }
  function indexFrames(files) {
    const map = new Map();
    for (const file of files) {
      const match = file.name.match(/(\d+)\.png$/i);
      if (!match || !Number.isSafeInteger(Number(match[1]))) throw Error("png");
      const n = Number(match[1]);
      if (map.has(n)) throw Error("duplicate");
      map.set(n, file);
    }
    const numbers = [...map.keys()].sort((a,b) => a-b);
    return {map, numbers};
  }
  function sequence(data, start, end) {
    if (!Number.isSafeInteger(start) || !Number.isSafeInteger(end) || start < 0 ||
        end < start || end - start >= 100000) throw Error("range");
    const missing = [], broken = [], same = [], changed = [];
    let format = null, prev = null;
    for (let i = start; i <= end; i++) {
      if (!data.has(i)) { missing.push(i); prev = null; continue; }
      const item = data.get(i);
      if (!item) { broken.push(i); prev = null; continue; }
      format ??= item.size;
      if (item.size !== format) changed.push(i);
      if (prev && item.digest && item.digest === prev.digest) same.push(i);
      prev = item;
    }
    return {format, missing:ranges(missing),broken:ranges(broken),same:ranges(same),changed:ranges(changed)};
  }
  return {sample,motion,ranges,indexFrames,sequence};
})();
if (typeof module !== "undefined") module.exports = StudioReview;

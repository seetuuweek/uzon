// Canvas2D painted textures for the Tokyo street (no text, no letters anywhere: signs are abstract shapes).
import * as THREE from "three";

export const rng = (seed: number) => {
  let s = seed >>> 0 || 1;
  return () => { s ^= s << 13; s >>>= 0; s ^= s >> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; };
};

const cache = new Map<string, THREE.CanvasTexture>();
export const ctex = (key: string, w: number, h: number, draw: (g: CanvasRenderingContext2D, r: () => number) => void, srgb = true) => {
  const hit = cache.get(key);
  if (hit) return hit;
  const c = document.createElement("canvas");
  c.width = w; c.height = h;
  const g = c.getContext("2d")!;
  let seed = 0;
  for (const ch of key) seed = (seed * 31 + ch.charCodeAt(0)) >>> 0;
  draw(g, rng(seed + 7));
  const t = new THREE.CanvasTexture(c);
  if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 8;
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  cache.set(key, t);
  return t;
};

/** wet asphalt: dark grain, cracks, patched squares, lane paint, crosswalk; alpha = how much reflection shows */
export const asphalt = () => ctex("asphalt", 1024, 4096, (g, r) => {
  g.fillStyle = "#1b1c22"; g.fillRect(0, 0, 1024, 4096);
  for (let i = 0; i < 60000; i++) {
    const v = 18 + r() * 34;
    g.fillStyle = `rgb(${v},${v + 1},${v + 6})`;
    g.fillRect(r() * 1024, r() * 4096, 1 + r() * 3, 1 + r() * 3);
  }
  for (let i = 0; i < 26; i++) { // patched repairs
    g.fillStyle = `rgba(${10 + r() * 20},${10 + r() * 20},${16 + r() * 20},0.5)`;
    g.fillRect(r() * 900, r() * 4000, 60 + r() * 200, 40 + r() * 160);
  }
  g.strokeStyle = "rgba(5,5,8,0.7)"; g.lineWidth = 2;
  for (let i = 0; i < 40; i++) { // cracks
    let x = r() * 1024, y = r() * 4096;
    g.beginPath(); g.moveTo(x, y);
    for (let k = 0; k < 8; k++) { x += (r() - 0.5) * 50; y += (r() - 0.5) * 50; g.lineTo(x, y); }
    g.stroke();
  }
  // worn white lines at the street edges (1024 px = 9 m wide)
  const px = 1024 / 9;
  g.fillStyle = "rgba(214,214,206,0.78)";
  for (const x of [0.55, 8.3]) g.fillRect(x * px, 0, 0.14 * px, 4096);
  // crosswalk stripes across the street near the store (texture y = street z, 4096 px = 64 m from z=-56 to z=8)
  const zpx = 4096 / 64;
  for (let k = 0; k < 9; k++) g.fillRect((0.9 + k * 0.85) * px, (56 - 7.5) * zpx, 0.45 * px, 3.2 * zpx);
  // grime on the paint
  for (let i = 0; i < 9000; i++) { g.fillStyle = `rgba(20,20,26,${0.3 + r() * 0.5})`; g.fillRect(r() * 1024, r() * 4096, 2 + r() * 4, 2 + r() * 4); }
});

/** reflection strength: 0 = matte asphalt, 1 = mirror puddle (red channel, linear) */
export const wetMap = () => ctex("wet", 512, 2048, (g, r) => {
  g.fillStyle = "rgb(120,120,120)"; g.fillRect(0, 0, 512, 2048);
  for (let i = 0; i < 70; i++) { // puddles: soft blobs
    const x = r() * 512, y = r() * 2048, rad = 14 + r() * 60;
    const gr = g.createRadialGradient(x, y, 0, x, y, rad);
    gr.addColorStop(0, "rgba(255,255,255,1)"); gr.addColorStop(0.7, "rgba(240,240,240,0.9)"); gr.addColorStop(1, "rgba(120,120,120,0)");
    g.fillStyle = gr; g.beginPath(); g.ellipse(x, y, rad * (1 + r()), rad, r() * 3, 0, Math.PI * 2); g.fill();
  }
  for (let i = 0; i < 20000; i++) { const v = 90 + r() * 60; g.fillStyle = `rgba(${v},${v},${v},0.25)`; g.fillRect(r() * 512, r() * 2048, 2, 2); }
}, false);

const WIN_WARM = ["#ffd9a0", "#ffc978", "#ffe7c2"];
const WIN_COOL = ["#cfe6ff", "#e9f4ff", "#b8d8ff"];

/** building facade: concrete/tile wall, window grid, some lit; returns [albedo, emissive] */
export const facade = (key: string, wm: number, hm: number, wall: string, floors: number) => {
  const W = 512, H = Math.round((512 * hm) / wm);
  const lit: { x: number; y: number; w: number; h: number; c: string }[] = [];
  const alb = ctex(`fac_${key}`, W, H, (g, r) => {
    g.fillStyle = wall; g.fillRect(0, 0, W, H);
    for (let i = 0; i < 9000; i++) { g.fillStyle = `rgba(${r() > 0.5 ? 255 : 0},${r() > 0.5 ? 255 : 0},${r() > 0.5 ? 255 : 0},0.035)`; g.fillRect(r() * W, r() * H, 3, 3); }
    // tile lines
    g.strokeStyle = "rgba(0,0,0,0.18)"; g.lineWidth = 1;
    for (let y = 0; y < H; y += 9) { g.beginPath(); g.moveTo(0, y); g.lineTo(W, y); g.stroke(); }
    // rain streaks / grime running down from sills
    for (let i = 0; i < 160; i++) { const x = r() * W; g.fillStyle = "rgba(10,10,15,0.13)"; g.fillRect(x, r() * H, 2 + r() * 3, 30 + r() * 120); }
    const fh = H / floors, cols = Math.max(2, Math.round(wm / 2.2));
    for (let f = 1; f < floors; f++) { // floor slabs
      g.fillStyle = "rgba(0,0,0,0.35)"; g.fillRect(0, H - f * fh - 4, W, 6);
      for (let c = 0; c < cols; c++) {
        const cw = W / cols, x = c * cw + cw * 0.14, y = H - (f + 1) * fh + fh * 0.2, w = cw * 0.72, h = fh * 0.55;
        g.fillStyle = "#0d0f17"; g.fillRect(x - 3, y - 3, w + 6, h + 6);
        const on = r() < 0.42;
        const col = on ? (r() < 0.6 ? WIN_WARM : WIN_COOL)[Math.floor(r() * 3)] : "#151a26";
        g.fillStyle = col; g.fillRect(x, y, w, h);
        if (on) {
          lit.push({ x, y, w, h, c: col });
          if (r() < 0.5) { g.fillStyle = "rgba(60,40,30,0.55)"; for (let b = 0; b < h; b += 6) g.fillRect(x, y + b, w, 3); } // blinds
        } else { g.fillStyle = "rgba(120,140,180,0.12)"; g.fillRect(x, y, w * 0.4, h); }
        g.fillStyle = "rgba(0,0,0,0.5)"; g.fillRect(x - 4, y + h + 2, w + 8, 4); // sill
      }
    }
    // ground floor: metal shutter
    g.fillStyle = "#3a3e48"; g.fillRect(0, H - fh, W, fh);
    for (let y = H - fh; y < H; y += 5) { g.fillStyle = "rgba(0,0,0,0.3)"; g.fillRect(0, y, W, 2); }
  });
  const emi = ctex(`facE_${key}`, W, H, (g) => {
    g.fillStyle = "#000"; g.fillRect(0, 0, W, H);
    // (re-uses the same rng sequence -> same windows; draw from the recorded list instead)
    for (const w of lit) { g.fillStyle = w.c; g.fillRect(w.x, w.y, w.w, w.h); }
  });
  return [alb, emi] as const;
};

const NEON = ["#ff3d7f", "#36e0ff", "#ffd23a", "#b46bff", "#ff7b2e", "#4dff9a"];

/** vertical sign: abstract shapes only (stripes, circles, chevrons) - no letters of any alphabet */
export const signTex = (seed: number) => ctex(`sign_${seed}`, 128, 512, (g, r) => {
  const a = NEON[seed % NEON.length], b = NEON[(seed * 3 + 1) % NEON.length];
  g.fillStyle = seed % 2 ? "#120a18" : a; g.fillRect(0, 0, 128, 512);
  g.fillStyle = seed % 2 ? a : "#fff6e8";
  const kind = seed % 3;
  for (let k = 0; k < 5; k++) {
    const y = 40 + k * 95;
    if (kind === 0) { g.beginPath(); g.arc(64, y + 20, 26, 0, Math.PI * 2); g.fill(); }
    else if (kind === 1) { g.fillRect(24, y, 80, 18); g.fillRect(24, y + 30, 50, 12); }
    else { g.beginPath(); g.moveTo(24, y); g.lineTo(64, y + 34); g.lineTo(104, y); g.lineTo(104, y + 16); g.lineTo(64, y + 50); g.lineTo(24, y + 16); g.fill(); }
  }
  g.strokeStyle = b; g.lineWidth = 10; g.strokeRect(5, 5, 118, 502);
  void r;
});

/** convenience-store window: bright interior, shelves and products as blurry colour blocks, no text */
export const storeWindow = () => ctex("storeWin", 1024, 384, (g, r) => {
  const gr = g.createLinearGradient(0, 0, 0, 384);
  gr.addColorStop(0, "#fbfdff"); gr.addColorStop(1, "#dfeef6");
  g.fillStyle = gr; g.fillRect(0, 0, 1024, 384);
  for (let s = 0; s < 4; s++) { // shelf rows seen through the glass
    const y = 120 + s * 62;
    g.fillStyle = "#b9c3cc"; g.fillRect(0, y + 44, 1024, 8);
    for (let x = 0; x < 1024; x += 14 + r() * 10) {
      const c = ["#ff6a5a", "#ffd34d", "#5ac8ff", "#7ee08a", "#ffffff", "#ff9ad5", "#9a7bff"][Math.floor(r() * 7)];
      g.fillStyle = c; g.fillRect(x, y + 44 - (20 + r() * 22), 9 + r() * 6, 44);
    }
  }
  g.fillStyle = "rgba(255,255,255,0.35)"; g.fillRect(0, 0, 1024, 70); // ceiling lights glare
  for (let x = 0; x < 1024; x += 256) { g.fillStyle = "#4a5562"; g.fillRect(x, 0, 10, 384); } // mullions
});

/** fascia band: three colour stripes (green / white / blue), no logo text */
export const fasciaTex = () => ctex("fascia", 1024, 128, (g) => {
  g.fillStyle = "#f6fbff"; g.fillRect(0, 0, 1024, 128);
  g.fillStyle = "#18b45b"; g.fillRect(0, 10, 1024, 34);
  g.fillStyle = "#1e6fe0"; g.fillRect(0, 84, 1024, 34);
});

/** the torn manga page: panels with drawings only (sky, a city, a face in silhouette), torn edge in alpha */
export const pageTex = () => ctex("page", 512, 720, (g, r) => {
  g.clearRect(0, 0, 512, 720);
  // torn outline
  g.beginPath();
  const pts: [number, number][] = [];
  for (let x = 12; x <= 500; x += 12) pts.push([x, 14 + r() * 10]);
  for (let y = 20; y <= 700; y += 12) pts.push([496 + r() * 10, y]);
  for (let x = 500; x >= 12; x -= 9) pts.push([x, 690 + (x > 260 ? -r() * 70 - (x - 260) * 0.25 : r() * 18)]); // ragged tear
  for (let y = 700; y >= 20; y -= 12) pts.push([10 + r() * 8, y]);
  g.moveTo(pts[0][0], pts[0][1]); for (const p of pts) g.lineTo(p[0], p[1]); g.closePath();
  g.fillStyle = "#eae6dc"; g.fill();
  g.save(); g.clip();
  // wet soak: grey blotches
  for (let i = 0; i < 26; i++) { const x = r() * 512, y = r() * 720, rad = 20 + r() * 90; const gr = g.createRadialGradient(x, y, 0, x, y, rad); gr.addColorStop(0, "rgba(120,120,130,0.35)"); gr.addColorStop(1, "rgba(120,120,130,0)"); g.fillStyle = gr; g.fillRect(x - rad, y - rad, rad * 2, rad * 2); }
  g.strokeStyle = "#111"; g.lineWidth = 6;
  const panels: [number, number, number, number][] = [[30, 34, 452, 200], [30, 250, 210, 230], [256, 250, 226, 230], [30, 496, 452, 180]];
  for (const [x, y, w, h] of panels) g.strokeRect(x, y, w, h);
  // panel 1: speed lines
  g.lineWidth = 2;
  for (let k = 0; k < 40; k++) { const a = r() * Math.PI * 2; g.beginPath(); g.moveTo(256 + Math.cos(a) * 30, 134 + Math.sin(a) * 30); g.lineTo(256 + Math.cos(a) * 260, 134 + Math.sin(a) * 260); g.stroke(); }
  g.fillStyle = "#111"; g.beginPath(); g.arc(256, 134, 36, 0, Math.PI * 2); g.fill();
  // panel 2: city skyline silhouette
  for (let x = 40; x < 230; x += 26) { const h = 60 + r() * 120; g.fillRect(x, 470 - h, 20, h); }
  // panel 3: girl's face outline (bob hair, big eye)
  g.lineWidth = 5; g.beginPath(); g.arc(370, 380, 70, Math.PI * 0.95, Math.PI * 2.05); g.stroke();
  g.beginPath(); g.ellipse(395, 380, 16, 22, 0, 0, Math.PI * 2); g.stroke(); g.fillRect(390, 378, 10, 12);
  // panel 4: screentone dots
  for (let y = 510; y < 670; y += 9) for (let x = 40; x < 476; x += 9) { g.beginPath(); g.arc(x + (y % 18 ? 4 : 0), y, 2.2, 0, Math.PI * 2); g.fill(); }
  g.restore();
}, true);

/** soft round sprite (rain splash / glow) */
export const dotTex = () => ctex("dot", 64, 64, (g) => {
  const gr = g.createRadialGradient(32, 32, 0, 32, 32, 32);
  gr.addColorStop(0, "rgba(255,255,255,1)"); gr.addColorStop(0.4, "rgba(255,255,255,0.6)"); gr.addColorStop(1, "rgba(255,255,255,0)");
  g.fillStyle = gr; g.fillRect(0, 0, 64, 64);
});
/** splash crown sprite: a thin ring with droplets */
export const splashTex = () => ctex("splash", 128, 64, (g) => {
  g.strokeStyle = "rgba(255,255,255,0.95)"; g.lineWidth = 3;
  g.beginPath(); g.ellipse(64, 48, 40, 10, 0, Math.PI, Math.PI * 2); g.stroke();
  g.fillStyle = "rgba(255,255,255,0.95)";
  for (const [x, y] of [[30, 26], [48, 14], [64, 10], [82, 16], [98, 28]]) { g.beginPath(); g.arc(x, y, 3, 0, Math.PI * 2); g.fill(); }
});

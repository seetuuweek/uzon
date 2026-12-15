// Painted textures for the mahalla street (sunny day). No text or letters anywhere.
import { ctex } from "../mio/paint";
export { rng } from "../mio/paint";

export const road = () => ctex("bk_road", 1024, 2048, (g, r) => {
  g.fillStyle = "#8d8a86"; g.fillRect(0, 0, 1024, 2048);
  for (let i = 0; i < 70000; i++) { const v = 110 + r() * 70; g.fillStyle = `rgba(${v},${v - 3},${v - 8},0.55)`; g.fillRect(r() * 1024, r() * 2048, 1 + r() * 3, 1 + r() * 3); }
  for (let i = 0; i < 40; i++) { g.fillStyle = `rgba(${90 + r() * 30},${88 + r() * 30},${84 + r() * 30},0.45)`; g.fillRect(r() * 1000, r() * 2000, 80 + r() * 260, 40 + r() * 160); } // patches
  for (let i = 0; i < 300; i++) { g.fillStyle = `rgba(196,176,140,${0.15 + r() * 0.25})`; g.beginPath(); g.arc(r() * 1024, r() * 2048, 4 + r() * 30, 0, 7); g.fill(); } // dust
  g.strokeStyle = "rgba(50,48,46,0.55)"; g.lineWidth = 2;
  for (let i = 0; i < 50; i++) { let x = r() * 1024, y = r() * 2048; g.beginPath(); g.moveTo(x, y); for (let k = 0; k < 7; k++) { x += (r() - 0.5) * 60; y += (r() - 0.5) * 60; g.lineTo(x, y); } g.stroke(); }
});

export const tiles = () => ctex("bk_tiles", 512, 512, (g, r) => {
  const cols = ["#c9b9a2", "#bcab93", "#d3c4ad", "#b4a38c"];
  for (let y = 0; y < 8; y++) for (let x = 0; x < 8; x++) { g.fillStyle = cols[Math.floor(r() * 4)]; g.fillRect(x * 64 + 2, y * 64 + 2, 60, 60); }
  g.fillStyle = "rgba(80,70,60,0.5)"; for (let k = 0; k <= 8; k++) { g.fillRect(k * 64 - 2, 0, 4, 512); g.fillRect(0, k * 64 - 2, 512, 4); }
});

/** stucco wall with windows (blue frames, white lace curtains) */
export const wall = (key: string, wall: string, wm: number, hm: number, wins: number) => {
  const W = 1024, H = Math.round((1024 * hm) / wm);
  return ctex(`bk_wall_${key}`, W, H, (g, r) => {
    g.fillStyle = wall; g.fillRect(0, 0, W, H);
    for (let i = 0; i < 26000; i++) { const s = r() > 0.5 ? 255 : 0; g.fillStyle = `rgba(${s},${s},${s},0.04)`; g.fillRect(r() * W, r() * H, 2 + r() * 4, 2 + r() * 4); }
    // damp/dirt band at the bottom + plinth
    const gr = g.createLinearGradient(0, H * 0.82, 0, H); gr.addColorStop(0, "rgba(90,70,50,0)"); gr.addColorStop(1, "rgba(90,70,50,0.35)");
    g.fillStyle = gr; g.fillRect(0, H * 0.82, W, H * 0.18);
    g.fillStyle = "#8a7a68"; g.fillRect(0, H * 0.93, W, H * 0.07);
    // cornice
    g.fillStyle = "rgba(255,255,255,0.35)"; g.fillRect(0, 0, W, H * 0.05); g.fillStyle = "rgba(0,0,0,0.18)"; g.fillRect(0, H * 0.05, W, 6);
    for (let k = 0; k < wins; k++) {
      const cw = W / wins, x = k * cw + cw * 0.24, w = cw * 0.52, y = H * 0.28, h = H * 0.38;
      g.fillStyle = "#1e5fb3"; g.fillRect(x - 12, y - 12, w + 24, h + 24);                // blue frame
      g.fillStyle = "#2d3e52"; g.fillRect(x, y, w, h);                                    // glass
      g.fillStyle = "rgba(255,255,255,0.82)";                                             // lace curtain
      for (let cy = y + 6; cy < y + h; cy += 14) for (let cx = x + 6; cx < x + w; cx += 14) { g.beginPath(); g.arc(cx, cy, 4, 0, 7); g.fill(); }
      g.fillStyle = "rgba(255,255,255,0.65)"; g.fillRect(x, y, w, h * 0.12);
      g.fillStyle = "#1e5fb3"; g.fillRect(x + w / 2 - 6, y, 12, h); g.fillRect(x, y + h * 0.45, w, 10);  // mullions
      g.fillStyle = "rgba(0,0,0,0.25)"; g.fillRect(x - 18, y + h + 12, w + 36, 10);   // sill shadow
    }
  });
};

/** the classic blue metal gate with a geometric (star + diamond) pattern */
export const gate = () => ctex("bk_gate", 512, 640, (g) => {
  g.fillStyle = "#1f6fd1"; g.fillRect(0, 0, 512, 640);
  g.strokeStyle = "#0e3f86"; g.lineWidth = 10; g.strokeRect(12, 12, 488, 616); g.beginPath(); g.moveTo(256, 12); g.lineTo(256, 628); g.stroke();
  g.fillStyle = "#e8eef6";
  for (const cx of [134, 378]) for (const cy of [150, 330, 510]) {
    g.beginPath(); for (let k = 0; k < 16; k++) { const a = (k / 16) * Math.PI * 2, rr = k % 2 ? 26 : 62; g.lineTo(cx + Math.cos(a) * rr, cy + Math.sin(a) * rr); } g.closePath(); g.fill();
    g.fillStyle = "#1f6fd1"; g.beginPath(); g.arc(cx, cy, 16, 0, 7); g.fill(); g.fillStyle = "#e8eef6";
  }
  g.fillStyle = "#ffd24a"; g.fillRect(232, 290, 14, 60); // handle
});

export const planks = () => ctex("bk_planks", 512, 512, (g, r) => {
  const cols = ["#a8693a", "#9a5e33", "#b6743f", "#8f552e"];
  for (let i = 0; i < 8; i++) { g.fillStyle = cols[i % 4]; g.fillRect(0, i * 64, 512, 64); g.fillStyle = "rgba(40,20,10,0.6)"; g.fillRect(0, i * 64, 512, 4); }
  for (let i = 0; i < 400; i++) { g.strokeStyle = `rgba(60,30,15,${0.1 + r() * 0.2})`; g.lineWidth = 1 + r() * 2; const y = r() * 512; g.beginPath(); g.moveTo(0, y); g.bezierCurveTo(170, y + (r() - 0.5) * 10, 340, y + (r() - 0.5) * 10, 512, y); g.stroke(); }
});

export const awning = () => ctex("bk_awning", 512, 256, (g) => {
  for (let i = 0; i < 8; i++) { g.fillStyle = i % 2 ? "#ffffff" : "#1fa25a"; g.fillRect(i * 64, 0, 64, 256); }
  // scalloped edge
  g.fillStyle = "rgba(0,0,0,0)"; g.globalCompositeOperation = "destination-out";
  for (let i = 0; i < 16; i++) { g.beginPath(); g.arc(i * 32 + 16, 256, 14, 0, Math.PI, true); g.fill(); }
  g.globalCompositeOperation = "source-over";
});

export const clay = () => ctex("bk_clay", 512, 512, (g, r) => {
  g.fillStyle = "#c98a5a"; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 30000; i++) { const v = r(); g.fillStyle = v > 0.5 ? "rgba(240,190,150,0.08)" : "rgba(90,50,30,0.08)"; g.fillRect(r() * 512, r() * 512, 3, 3); }
  for (let i = 0; i < 18; i++) { g.strokeStyle = "rgba(255,240,220,0.35)"; g.lineWidth = 6; g.beginPath(); const y = 30 + i * 28; g.moveTo(0, y); g.lineTo(512, y + (r() - 0.5) * 20); g.stroke(); } // hand-smoothed rings
});

/** the blue-and-white cotton pattern of Uzbek teapots and piyolas */
export const paxta = () => ctex("bk_paxta", 512, 256, (g) => {
  g.fillStyle = "#f7f8fb"; g.fillRect(0, 0, 512, 256);
  g.fillStyle = "#1e4fb0";
  for (let i = 0; i < 6; i++) {
    const cx = 42 + i * 86, cy = 128;
    for (let k = 0; k < 5; k++) { const a = (k / 5) * Math.PI * 2; g.beginPath(); g.ellipse(cx + Math.cos(a) * 18, cy + Math.sin(a) * 18, 12, 18, a, 0, 7); g.fill(); }
    g.fillStyle = "#ffd24a"; g.beginPath(); g.arc(cx, cy, 6, 0, 7); g.fill(); g.fillStyle = "#1e4fb0";
  }
  g.fillRect(0, 0, 512, 22); g.fillRect(0, 234, 512, 22);
  g.fillStyle = "#ffd24a"; g.fillRect(0, 22, 512, 6); g.fillRect(0, 228, 512, 6);
});

export const somsa = () => ctex("bk_somsa", 256, 256, (g, r) => {
  const gr = g.createRadialGradient(128, 110, 10, 128, 128, 150); gr.addColorStop(0, "#f2c066"); gr.addColorStop(0.6, "#d9953f"); gr.addColorStop(1, "#a8612a");
  g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 260; i++) { g.fillStyle = r() > 0.3 ? "#fff3d6" : "#2a1a10"; g.beginPath(); g.ellipse(r() * 256, r() * 256, 3, 1.6, r() * 3, 0, 7); g.fill(); } // sesame + nigella
  for (let i = 0; i < 30; i++) { g.fillStyle = "rgba(120,60,20,0.25)"; g.beginPath(); g.arc(r() * 256, r() * 256, 6 + r() * 14, 0, 7); g.fill(); }
});

export const non = () => ctex("bk_non", 256, 256, (g, r) => {
  const gr = g.createRadialGradient(128, 128, 20, 128, 128, 128); gr.addColorStop(0, "#f6dcaa"); gr.addColorStop(0.45, "#e9c07c"); gr.addColorStop(0.75, "#c9853e"); gr.addColorStop(1, "#9b5a26");
  g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
  g.fillStyle = "rgba(120,70,30,0.5)"; for (let k = 0; k < 40; k++) { const a = (k / 40) * Math.PI * 2, rr = 20 + (k % 4) * 12; g.beginPath(); g.arc(128 + Math.cos(a) * rr, 128 + Math.sin(a) * rr, 2.5, 0, 7); g.fill(); } // stamp pattern
  for (let i = 0; i < 120; i++) { g.fillStyle = "#fff3d6"; g.beginPath(); g.ellipse(r() * 256, r() * 256, 2.4, 1.2, r() * 3, 0, 7); g.fill(); }
});

export const cloud = (seed: number) => ctex(`bk_cloud_${seed}`, 512, 256, (g, r) => {
  for (let k = 0; k < 14; k++) {
    const x = 90 + r() * 330, y = 120 + (r() - 0.5) * 60, rr = 40 + r() * 60;
    const gr = g.createRadialGradient(x, y - rr * 0.3, rr * 0.1, x, y, rr);
    gr.addColorStop(0, "rgba(255,255,255,1)"); gr.addColorStop(0.7, "rgba(240,246,255,0.95)"); gr.addColorStop(1, "rgba(220,232,250,0)");
    g.fillStyle = gr; g.beginPath(); g.arc(x, y, rr, 0, 7); g.fill();
  }
  void seed;
});

export const leaves = () => ctex("bk_leaves", 256, 256, (g, r) => {
  g.fillStyle = "#3f8f3a"; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 900; i++) { g.fillStyle = ["#5aac45", "#2f7a2e", "#78c25a", "#3a8a36"][Math.floor(r() * 4)]; g.beginPath(); g.ellipse(r() * 256, r() * 256, 6 + r() * 6, 3 + r() * 3, r() * 3, 0, 7); g.fill(); }
});

export const bark = () => ctex("bk_bark", 128, 512, (g, r) => {
  g.fillStyle = "#c8bba6"; g.fillRect(0, 0, 128, 512); // chinar bark: pale patches
  for (let i = 0; i < 90; i++) { g.fillStyle = ["#9a8f78", "#e2d9c4", "#7d8a6a"][Math.floor(r() * 3)]; g.beginPath(); g.ellipse(r() * 128, r() * 512, 8 + r() * 18, 10 + r() * 30, r(), 0, 7); g.fill(); }
});

export const tileDome = () => ctex("bk_dome", 512, 256, (g, r) => {
  g.fillStyle = "#1aa3b8"; g.fillRect(0, 0, 512, 256);
  g.strokeStyle = "#0c6f86"; g.lineWidth = 3;
  for (let x = 0; x < 512; x += 32) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x + 16, 256); g.stroke(); }
  for (let i = 0; i < 2000; i++) { g.fillStyle = `rgba(255,255,255,${r() * 0.12})`; g.fillRect(r() * 512, r() * 256, 3, 3); }
});

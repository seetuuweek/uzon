// Bek: our own flat 2D courier (big round head, stick limbs, thick black outline, flat colours), drawn with Canvas2D.
// Design canvas 600 x 900 units, soles at y = 880, head top at y = 45 -> 835 units = 1.47 m.
import * as THREE from "three";
import type { Expr, Arms } from "./story";

export const W = 600, H = 900, FEET = 880, TOP = 45;
export const UNIT = 1.47 / (FEET - TOP);
const RES = 2;

const INK = "#121216";
const HEAD = "#fbfaf6", HEAD_SH = "#e6e3de";
const BLUSH = "rgba(255,140,150,0.45)";
const CAP = "#e23b33", CAP_SH = "#b82a25", CAP_FRONT = "#ffffff";
const JACKET = "#2f6fe4", JACKET_SH = "#2253b5", STRIPE = "#ffffff";
const STRAP = "#ffc93c";
const HAND = "#e9b48a";
const SHOE = "#ffffff", SHOE_SH = "#d2d6de", SHOE_ACC = "#e23b33";
const MOUTH = "#6a1824", TONGUE = "#ec7a84";

type G = CanvasRenderingContext2D;
type P = [number, number];

const pathC = (g: G, pts: P[], close = true) => {
  g.beginPath(); g.moveTo(pts[0][0], pts[0][1]);
  const n = pts.length;
  for (let i = 0; i < (close ? n : n - 1); i++) {
    const p0 = pts[(i - 1 + n) % n], p1 = pts[i], p2 = pts[(i + 1) % n], p3 = pts[(i + 2) % n];
    const a = close || i > 0 ? p0 : p1, d = close || i < n - 2 ? p3 : p2;
    g.bezierCurveTo(p1[0] + (p2[0] - a[0]) / 6, p1[1] + (p2[1] - a[1]) / 6, p2[0] - (d[0] - p1[0]) / 6, p2[1] - (d[1] - p1[1]) / 6, p2[0], p2[1]);
  }
  if (close) g.closePath();
};
const shape = (g: G, pts: P[], fill: string, lw = 12) => { pathC(g, pts); g.fillStyle = fill; g.fill(); if (lw) { g.lineWidth = lw; g.strokeStyle = INK; g.lineJoin = "round"; g.stroke(); } };
const stroke = (g: G, pts: P[], lw = 10, col = INK) => { pathC(g, pts, false); g.lineWidth = lw; g.strokeStyle = col; g.lineCap = "round"; g.lineJoin = "round"; g.stroke(); };
const circle = (g: G, x: number, y: number, r: number, fill: string, lw = 0) => { g.beginPath(); g.arc(x, y, r, 0, Math.PI * 2); g.fillStyle = fill; g.fill(); if (lw) { g.lineWidth = lw; g.strokeStyle = INK; g.stroke(); } };
const ellipse = (g: G, x: number, y: number, rx: number, ry: number, fill: string, lw = 0, rot = 0) => { g.beginPath(); g.ellipse(x, y, rx, ry, rot, 0, Math.PI * 2); g.fillStyle = fill; g.fill(); if (lw) { g.lineWidth = lw; g.strokeStyle = INK; g.stroke(); } };
const clipTo = (g: G, pts: P[], paint: () => void) => { g.save(); pathC(g, pts); g.clip(); paint(); g.restore(); };

// head: a slightly wide circle, centre (300, 222), r 177 (x) / 172 (y)
const HC: P = [300, 222];
const headPts = (): P[] => { const o: P[] = []; for (let i = 0; i < 40; i++) { const a = (i / 40) * Math.PI * 2; o.push([HC[0] + Math.cos(a) * 178, HC[1] + Math.sin(a) * 174 * (Math.sin(a) > 0 ? 0.97 : 1)]); } return o; };

const SH_L: P = [238, 452], SH_R: P = [362, 452];
const ARMS: Record<Arms, [P[], P[]]> = {
  down: [[SH_L, [205, 530], [196, 610]], [SH_R, [395, 530], [404, 610]]],
  up: [[SH_L, [150, 400], [118, 290]], [SH_R, [450, 400], [482, 290]]],
  point: [[SH_L, [150, 440], [62, 418]], [SH_R, [395, 530], [404, 610]]],
  scratch: [[SH_L, [205, 530], [196, 610]], [SH_R, [470, 360], [452, 120]]],
  shrug: [[SH_L, [180, 520], [112, 470]], [SH_R, [420, 520], [488, 470]]],
  wave: [[SH_L, [205, 530], [196, 610]], [SH_R, [455, 400], [500, 290]]],
};

const eyes = (g: G, expr: Expr, look: number, blink: boolean) => {
  const ex = [236, 364], ey = 228;
  for (let k = 0; k < 2; k++) {
    const x = ex[k];
    if (blink && expr !== "squeeze" && expr !== "dazed") { stroke(g, [[x - 34, ey + 4], [x, ey + 14], [x + 34, ey + 4]], 10); continue; }
    switch (expr) {
      case "shock":
        ellipse(g, x, ey, 40, 46, "#ffffff", 9); circle(g, x + look * 10, ey + 4, 9, INK); break;
      case "look":
        ellipse(g, x, ey, 38, 42, "#ffffff", 9); circle(g, x + look * 16, ey + 6, 15, INK); circle(g, x + look * 16 - 5, ey, 4, "#ffffff"); break;
      case "nervous":
        ellipse(g, x, ey, 34, 38, "#ffffff", 9); circle(g, x + look * 10, ey + 8, 8, INK); break;
      case "deadpan": case "smirk": {
        ellipse(g, x, ey, 38, 40, "#ffffff", 9); circle(g, x + look * 14, ey + 12, 14, INK);
        // heavy lids over the top half
        g.save(); g.beginPath(); g.ellipse(x, ey, 38, 40, 0, 0, Math.PI * 2); g.clip();
        g.fillStyle = HEAD_SH; g.fillRect(x - 40, ey - 44, 80, expr === "smirk" ? 40 : 44); g.restore();
        stroke(g, [[x - 38, ey - (expr === "smirk" ? 4 : 0)], [x + 38, ey - (expr === "smirk" ? 4 : 0)]], 9);
        g.beginPath(); g.ellipse(x, ey, 38, 40, 0, 0, Math.PI * 2); g.lineWidth = 9; g.strokeStyle = INK; g.stroke();
        break;
      }
      case "squeeze":
        stroke(g, k === 0 ? [[x - 30, ey - 22], [x + 20, ey], [x - 30, ey + 22]] : [[x + 30, ey - 22], [x - 20, ey], [x + 30, ey + 22]], 11); break;
      case "dazed": {
        g.beginPath();
        for (let t = 0; t < 18; t++) { const a = t * 0.75, r = 3 + t * 2; const px = x + Math.cos(a) * r, py = ey + Math.sin(a) * r; if (t) g.lineTo(px, py); else g.moveTo(px, py); }
        g.lineWidth = 6; g.strokeStyle = INK; g.stroke(); break;
      }
      case "sigh":
        stroke(g, [[x - 32, ey + 2], [x, ey - 10], [x + 32, ey + 2]], 10); break;
      default:
        ellipse(g, x, ey, 38, 42, "#ffffff", 9); circle(g, x + look * 14, ey + 6, 14, INK);
    }
  }
  // brows
  const br = expr === "shock" ? [-26, -26] : expr === "nervous" ? [-14, -4] : expr === "deadpan" || expr === "smirk" ? [6, 6] : expr === "squeeze" ? [8, 8] : [-6, -6];
  if (expr !== "dazed") {
    stroke(g, [[204, 168 + br[0] + (expr === "nervous" ? -8 : 0)], [262, 166 + br[0]]], 9);
    stroke(g, [[338, 166 + br[1]], [396, 168 + br[1] + (expr === "nervous" ? -8 : 0)]], 9);
  }
};

const mouth = (g: G, expr: Expr) => {
  const y = 318;
  switch (expr) {
    case "shock": shape(g, [[280, y - 22], [320, y - 22], [330, y + 10], [300, y + 34], [270, y + 10]], MOUTH, 9); ellipse(g, 300, y + 18, 16, 9, TONGUE); break;
    case "nervous": stroke(g, [[262, y], [278, y - 8], [294, y], [310, y - 8], [326, y], [340, y - 8]], 8); break;
    case "deadpan": stroke(g, [[270, y], [330, y]], 9); break;
    case "smirk": stroke(g, [[266, y + 2], [306, y + 4], [336, y - 12]], 9); break;
    case "squeeze": shape(g, [[262, y - 16], [338, y - 16], [334, y + 16], [266, y + 16]], "#ffffff", 9); stroke(g, [[264, y], [336, y]], 5); for (const x of [282, 300, 318]) stroke(g, [[x, y - 14], [x, y + 14]], 4); break;
    case "dazed": stroke(g, [[264, y + 4], [284, y - 6], [304, y + 4], [324, y - 6], [338, y + 2]], 8); break;
    case "sigh": ellipse(g, 300, y + 4, 12, 10, MOUTH, 8); break;
    default: stroke(g, [[280, y], [300, y + 6], [320, y]], 8);
  }
};

export const drawBek = (g: G, expr: Expr, arms: Arms, look: number, blink: boolean, wave = 0) => {
  g.clearRect(0, 0, W, H);
  // legs + shoes
  for (const s of [-1, 1]) {
    const x = 300 + s * 44;
    stroke(g, [[x, 640], [x + s * 4, 760], [x + s * 6, 850]], 15);
    const sx = x + s * 14;
    shape(g, [[sx - 48, 848], [sx - 30, 826], [sx + 24, 826], [sx + 50, 852], [sx + 50, 878], [sx - 50, 880]], SHOE, 10);
    g.fillStyle = SHOE_SH; g.fillRect(sx - 46, 864, 94, 12);
    stroke(g, [[sx - 10, 834], [sx + 24, 846]], 6, SHOE_ACC);
  }
  // arms (behind the torso where they start)
  const [la, ra] = ARMS[arms];
  const rArm = arms === "wave" ? ra.map(([x, y], i) => (i === 2 ? [x + Math.sin(wave) * 26, y + Math.cos(wave) * 8] : [x, y]) as P) : ra;
  for (const a of [la, rArm]) stroke(g, a, 15);
  // torso: short rounded jacket with a stripe and a bag strap
  const torso: P[] = [[246, 400], [300, 392], [354, 400], [392, 470], [400, 590], [372, 652], [300, 660], [228, 652], [200, 590], [208, 470]];
  shape(g, torso, JACKET, 12);
  clipTo(g, torso, () => {
    g.fillStyle = JACKET_SH; g.fillRect(340, 380, 80, 300);
    g.fillStyle = STRIPE; g.fillRect(190, 560, 220, 22);
    g.save(); g.translate(300, 520); g.rotate(-0.72); g.fillStyle = STRAP; g.fillRect(-160, -18, 320, 36); g.restore();
  });
  stroke(g, [[300, 404], [300, 552]], 5, JACKET_SH);
  // hands
  for (const a of [la, rArm]) { const [x, y] = a[a.length - 1]; circle(g, x, y, 24, HAND, 9); }
  if (arms === "point") { const [x, y] = la[2]; stroke(g, [[x, y], [x - 40, y - 6]], 12); } // index finger
  // head
  const hp = headPts();
  shape(g, hp, HEAD, 14);
  clipTo(g, hp, () => { ellipse(g, 330, 360, 220, 90, HEAD_SH); });
  ellipse(g, 196, 286, 30, 18, BLUSH); ellipse(g, 404, 286, 30, 18, BLUSH);
  eyes(g, expr, look, blink);
  mouth(g, expr);
  if (expr === "nervous") shape(g, [[438, 150], [452, 182], [440, 200], [426, 186]], "#9ad8ff", 6);
  // cap: crown band over the top of the head + white front panel + brim
  const crown: P[] = [[126, 160], [170, 88], [240, 52], [300, 44], [360, 52], [430, 88], [474, 160], [430, 150], [300, 138], [170, 150]];
  shape(g, crown, CAP, 13);
  clipTo(g, crown, () => { g.fillStyle = CAP_SH; g.fillRect(380, 30, 120, 160); });
  shape(g, [[250, 62], [300, 54], [350, 62], [360, 132], [300, 128], [240, 132]], CAP_FRONT, 8);
  shape(g, [[120, 162], [300, 146], [480, 162], [470, 186], [300, 172], [130, 186]], CAP_SH, 11);
  circle(g, 300, 47, 10, CAP_SH, 6);
};

const cache = new Map<string, THREE.CanvasTexture>();
export const bekTex = (expr: Expr, arms: Arms, look: number, blink: boolean, wave = 0) => {
  const wq = arms === "wave" ? Math.round(wave * 4) / 4 : 0;
  const key = `${expr}_${arms}_${look}_${blink ? 1 : 0}_${wq}`;
  let t = cache.get(key);
  if (t) return t;
  const c = document.createElement("canvas");
  c.width = W * RES; c.height = H * RES;
  const g = c.getContext("2d")!;
  g.scale(RES, RES);
  drawBek(g, expr, arms, look, blink, wq);
  t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
  cache.set(key, t);
  return t;
};

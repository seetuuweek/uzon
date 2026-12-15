// Mio: a flat hand-drawn 2D anime girl on a paper card (Canvas2D), bold black outline, flat cel shading.
// Design canvas 700 x 1100 units, feet (soles) at y = 1080, head top ~ y = 70; 1020 units = 1.58 m.
// The card is drawn once per (mouth, blink) state and cached; the 3D world never shades her (she stays paper).
import * as THREE from "three";

export const W = 700, H = 1100, FEET = 1080;
export const UNIT = 1.58 / (FEET - 60); // metres per design unit
const RES = 2; // texture pixels per design unit

const INK = "#101014";
const SKIN = "#ffe3cf", SKIN_SH = "#f4bfa6";
const HAIR = "#ff8a26", HAIR_SH = "#e05f12", HAIR_HI = "#ffb062";
const HOOD = "#ffd43b", HOOD_SH = "#e9a91e", HOOD_DK = "#c98710";
const EYE = "#2bbd6e", EYE_DK = "#0f5a33", EYE_HI = "#a6f5c8";
const SOCK = "#f4f2ee", SHOE = "#f7f7f7", SHOE_SH = "#c9ccd6", SOLE = "#3a3d4a";

type G = CanvasRenderingContext2D;
type P = [number, number];

const path = (g: G, pts: P[], close = true) => {
  g.beginPath();
  g.moveTo(pts[0][0], pts[0][1]);
  // Catmull-Rom through the points -> smooth hand-drawn curves
  const n = pts.length;
  for (let i = 0; i < (close ? n : n - 1); i++) {
    const p0 = pts[(i - 1 + n) % n], p1 = pts[i], p2 = pts[(i + 1) % n], p3 = pts[(i + 2) % n];
    const a = close || i > 0 ? p0 : p1, d = close || i < n - 2 ? p3 : p2;
    g.bezierCurveTo(p1[0] + (p2[0] - a[0]) / 6, p1[1] + (p2[1] - a[1]) / 6, p2[0] - (d[0] - p1[0]) / 6, p2[1] - (d[1] - p1[1]) / 6, p2[0], p2[1]);
  }
  if (close) g.closePath();
};
const fillInk = (g: G, pts: P[], fill: string, lw = 7, close = true) => {
  path(g, pts, close);
  if (close) { g.fillStyle = fill; g.fill(); }
  g.lineWidth = lw; g.strokeStyle = INK; g.lineJoin = "round"; g.lineCap = "round"; g.stroke();
};
const fillOnly = (g: G, pts: P[], fill: string) => { path(g, pts); g.fillStyle = fill; g.fill(); };
const line = (g: G, pts: P[], lw = 5, col = INK) => { path(g, pts, false); g.lineWidth = lw; g.strokeStyle = col; g.lineCap = "round"; g.stroke(); };
const ell = (g: G, x: number, y: number, rx: number, ry: number, fill: string, lw = 0, rot = 0) => {
  g.beginPath(); g.ellipse(x, y, rx, ry, rot, 0, Math.PI * 2); g.fillStyle = fill; g.fill();
  if (lw) { g.lineWidth = lw; g.strokeStyle = INK; g.stroke(); }
};
/** clip to a shape, paint inside it, restore (flat cel shadows that never leave their part) */
const inside = (g: G, pts: P[], paint: () => void) => { g.save(); path(g, pts); g.clip(); paint(); g.restore(); };

// ---------------- parts ----------------
const FACE: P[] = [[350, 128], [418, 150], [438, 222], [425, 278], [392, 318], [350, 336], [308, 318], [275, 278], [262, 222], [282, 150]];

const hairBack = (g: G) => fillInk(g, [[350, 62], [452, 92], [494, 182], [500, 300], [480, 352], [430, 340], [402, 260], [298, 260], [270, 340], [220, 352], [200, 300], [206, 182], [248, 92]], HAIR_SH);

const legs = (g: G) => {
  for (const s of [-1, 1]) {
    const x = 350 + s * 46;
    fillInk(g, [[x - 26, 640], [x + 26, 640], [x + 22, 860], [x + 18, 990], [x - 18, 990], [x - 22, 860]], SKIN);
    inside(g, [[x - 26, 640], [x + 26, 640], [x + 22, 860], [x + 18, 990], [x - 18, 990], [x - 22, 860]], () => fillOnly(g, [[x + s * 4, 640], [x + 30, 640], [x + 30, 1000], [x + s * 8, 1000]], SKIN_SH));
    fillInk(g, [[x - 21, 930], [x + 21, 930], [x + 20, 1010], [x - 20, 1010]], SOCK, 6);
    // sneaker, toe pointing slightly outward
    const t = s * 14;
    fillInk(g, [[x - 30 + t, 1000], [x - 18, 985], [x + 20, 985], [x + 34 + t, 1010], [x + 40 + t, 1062], [x - 40 + t, 1066]], SHOE, 7);
    fillOnly(g, [[x - 38 + t, 1046], [x + 38 + t, 1044], [x + 40 + t, 1062], [x - 40 + t, 1066]], SHOE_SH);
    line(g, [[x - 40 + t, 1066], [x + 40 + t, 1062]], 9, SOLE);
  }
};

const HOODIE: P[] = [[258, 352], [300, 334], [350, 342], [400, 334], [442, 352], [498, 392], [512, 470], [514, 560], [500, 652], [350, 668], [200, 652], [186, 560], [188, 470], [202, 392]];

const hoodie = (g: G) => {
  // hood lying behind the neck
  fillInk(g, [[268, 344], [350, 318], [432, 344], [416, 372], [350, 384], [284, 372]], HOOD_SH);
  fillInk(g, HOODIE, HOOD);
  inside(g, HOODIE, () => {
    fillOnly(g, [[420, 330], [520, 380], [520, 680], [430, 680], [452, 560], [440, 440]], HOOD_SH); // flat cel shadow, right side
    fillOnly(g, [[180, 610], [520, 600], [520, 680], [180, 680]], HOOD_SH);                          // ribbed hem band
    line(g, [[192, 612], [508, 604]], 5);
  });
  // big front pocket
  fillInk(g, [[280, 520], [420, 520], [446, 592], [254, 592]], HOOD, 6);
  line(g, [[296, 524], [270, 590]], 4, HOOD_DK); line(g, [[404, 524], [430, 590]], 4, HOOD_DK);
  // neckline + drawstrings
  fillInk(g, [[312, 340], [350, 362], [388, 340], [372, 354], [350, 370], [328, 354]], HOOD_DK, 5);
  line(g, [[334, 366], [330, 420], [334, 436]], 4); line(g, [[366, 366], [370, 412], [366, 430]], 4);
  ell(g, 334, 440, 6, 8, HOOD_DK, 3); ell(g, 366, 434, 6, 8, HOOD_DK, 3);
  // fold lines of an oversized hoodie
  line(g, [[262, 420], [250, 500]], 4, HOOD_DK); line(g, [[440, 430], [452, 498]], 4, HOOD_DK); line(g, [[350, 470], [354, 505]], 3, HOOD_DK);
};

const arms = (g: G) => {
  for (const s of [-1, 1]) {
    const x0 = 350 + s * 150;
    // long sleeve hanging, slightly away from the body (nervous)
    const sleeve: P[] = [[x0 - s * 6, 372], [x0 + s * 40, 410], [x0 + s * 62, 520], [x0 + s * 66, 600], [x0 + s * 26, 612], [x0 + s * 8, 520], [x0 - s * 12, 440]];
    fillInk(g, sleeve, HOOD);
    inside(g, sleeve, () => fillOnly(g, [[x0 + s * 30, 380], [x0 + s * 90, 400], [x0 + s * 90, 640], [x0 + s * 50, 640]], HOOD_SH));
    fillInk(g, [[x0 + s * 24, 596], [x0 + s * 68, 588], [x0 + s * 70, 618], [x0 + s * 26, 626]], HOOD_SH, 6); // cuff
    // only the fingertips peek out of the oversized sleeve
    fillInk(g, [[x0 + s * 32, 622], [x0 + s * 62, 618], [x0 + s * 60, 650], [x0 + s * 48, 664], [x0 + s * 34, 652]], SKIN, 6);
    line(g, [[x0 + s * 42, 632], [x0 + s * 42, 656]], 3); line(g, [[x0 + s * 52, 630], [x0 + s * 52, 654]], 3);
  }
};

const neck = (g: G) => {
  fillInk(g, [[328, 300], [372, 300], [376, 352], [324, 352]], SKIN, 6);
  fillOnly(g, [[330, 304], [370, 304], [372, 330], [328, 326]], SKIN_SH);
};

const face = (g: G, mouth: number, blink: boolean) => {
  fillInk(g, FACE, SKIN);
  // hair shadow across the forehead (flat cel)
  inside(g, FACE, () => fillOnly(g, [[262, 120], [438, 120], [438, 190], [404, 176], [376, 200], [350, 178], [316, 198], [290, 176], [262, 196]], SKIN_SH));
  // ears
  fillInk(g, [[262, 214], [246, 220], [248, 256], [266, 262]], SKIN, 5);
  fillInk(g, [[438, 214], [454, 220], [452, 256], [434, 262]], SKIN, 5);
  // eyes: huge, green, scared-amazed (wide open, small pupils)
  for (const s of [-1, 1]) {
    const ex = 350 + s * 44, ey = 236;
    if (blink) {
      line(g, [[ex - 30, ey + 6], [ex, ey + 14], [ex + 30, ey + 6]], 7);
      line(g, [[ex + s * 30, ey + 4], [ex + s * 38, ey - 2]], 5);
      continue;
    }
    ell(g, ex, ey, 29, 36, "#ffffff");
    ell(g, ex, ey + 4, 21, 28, EYE);
    g.save(); g.beginPath(); g.ellipse(ex, ey + 4, 21, 28, 0, 0, Math.PI * 2); g.clip();
    ell(g, ex, ey - 18, 26, 16, EYE_DK); // upper iris shade
    ell(g, ex, ey + 20, 14, 8, EYE_HI);  // lower iris glow
    g.restore();
    ell(g, ex, ey + 4, 8, 11, "#06301a"); // small pupil = fear
    ell(g, ex - s * 8, ey - 6, 7, 9, "#ffffff"); ell(g, ex + s * 9, ey + 16, 3.5, 3.5, "#ffffff");
    // thick upper lash line, thin lower lid
    line(g, [[ex - 33, ey - 24], [ex - 10, ey - 38], [ex + 14, ey - 38], [ex + 33, ey - 26]], 9);
    line(g, [[ex + s * 31, ey - 26], [ex + s * 40, ey - 33]], 6);
    line(g, [[ex - 20, ey + 38], [ex + 18, ey + 38]], 3);
    // brows raised high and tilted up in the middle (amazed + scared)
    line(g, [[ex - s * 26, ey - 50], [ex - s * 2, ey - 62], [ex + s * 22, ey - 58]], 6);
  }
  // tiny nose
  line(g, [[352, 266], [347, 278], [353, 280]], 3.5);
  // mouth: 0 closed, 1 half, 2 open
  if (mouth === 0) line(g, [[336, 300], [350, 303], [364, 299]], 4.5);
  else if (mouth === 1) { fillInk(g, [[334, 296], [350, 292], [366, 296], [360, 308], [350, 312], [340, 308]], "#7a1f2b", 4.5); ell(g, 350, 307, 7, 3, "#e8707a"); }
  else { fillInk(g, [[330, 292], [350, 286], [370, 292], [366, 314], [350, 322], [334, 314]], "#6a1824", 4.5); ell(g, 350, 314, 10, 5, "#e8707a"); fillOnly(g, [[336, 292], [364, 292], [362, 297], [338, 297]], "#ffffff"); }
  // little sweat drop (nervous)
  fillInk(g, [[430, 168], [438, 186], [432, 198], [424, 190]], "#bfe8ff", 4);
};

const hairFront = (g: G) => {
  // bob: rounded crown, blunt bangs with points, side locks to the jaw
  const crown: P[] = [[350, 58], [420, 70], [470, 118], [490, 190], [470, 186], [446, 140], [404, 112], [350, 104], [296, 112], [254, 140], [230, 186], [210, 190], [230, 118], [280, 70]];
  fillInk(g, crown, HAIR);
  const bangs: P[] = [[246, 132], [300, 100], [350, 96], [402, 100], [454, 132], [450, 190], [430, 168], [418, 196], [396, 160], [378, 192], [356, 156], [334, 194], [314, 158], [298, 194], [280, 166], [262, 196]];
  fillInk(g, bangs, HAIR);
  for (const s of [-1, 1]) {
    const lock: P[] = [[350 + s * 92, 150], [350 + s * 132, 196], [350 + s * 140, 288], [350 + s * 130, 344], [350 + s * 112, 330], [350 + s * 100, 282], [350 + s * 88, 210]];
    fillInk(g, lock, HAIR);
    inside(g, lock, () => fillOnly(g, [[350 + s * 120, 150], [350 + s * 160, 150], [350 + s * 160, 360], [350 + s * 124, 360]], HAIR_SH));
  }
  inside(g, crown, () => { fillOnly(g, [[420, 60], [500, 60], [500, 200], [460, 160]], HAIR_SH); });
  // anime hair shine band
  fillOnly(g, [[290, 84], [320, 76], [324, 90], [296, 98]], HAIR_HI); fillOnly(g, [[340, 74], [380, 74], [378, 88], [342, 88]], HAIR_HI);
  line(g, [[300, 104], [292, 150]], 3, HAIR_SH); line(g, [[404, 104], [414, 150]], 3, HAIR_SH);
};

export const drawMio = (g: G, mouth: number, blink: boolean) => {
  g.clearRect(0, 0, W, H);
  hairBack(g);
  legs(g);
  neck(g);
  hoodie(g);
  arms(g);
  face(g, mouth, blink);
  hairFront(g);
};

/** a flat 2D hand (with the yellow sleeve cuff) pushing up out of the page: canvas 300 x 520 */
export const HAND_W = 300, HAND_H = 520;
export const drawHand = (g: G) => {
  g.clearRect(0, 0, HAND_W, HAND_H);
  fillInk(g, [[96, 330], [204, 330], [214, 520], [86, 520]], HOOD);
  fillOnly(g, [[150, 334], [204, 334], [212, 516], [160, 516]], HOOD_SH);
  fillInk(g, [[90, 322], [210, 322], [214, 370], [86, 370]], HOOD_SH, 6);
  // open palm, fingers spread, reaching up
  const palm: P[] = [[100, 330], [96, 250], [70, 170], [66, 140], [86, 136], [112, 200], [108, 100], [126, 94], [140, 180], [148, 70], [168, 70], [170, 176], [186, 92], [206, 98], [196, 190], [222, 128], [242, 138], [216, 236], [204, 330]];
  fillInk(g, palm, SKIN, 7);
  inside(g, palm, () => fillOnly(g, [[170, 200], [260, 120], [260, 340], [180, 340]], SKIN_SH));
  line(g, [[124, 270], [150, 262], [176, 272]], 3);
};

// ---------------- textures ----------------
const cache = new Map<string, THREE.CanvasTexture>();
const tex = (key: string, w: number, h: number, draw: (g: G) => void) => {
  let t = cache.get(key);
  if (t) return t;
  const c = document.createElement("canvas");
  c.width = w * RES; c.height = h * RES;
  const g = c.getContext("2d")!;
  g.scale(RES, RES);
  draw(g);
  t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
  cache.set(key, t);
  return t;
};
export const mioTex = (mouth: number, blink: boolean) => tex(`mio_${mouth}_${blink ? 1 : 0}`, W, H, (g) => drawMio(g, mouth, blink));
export const handTex = () => tex("hand", HAND_W, HAND_H, drawHand);

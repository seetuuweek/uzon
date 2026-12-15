// "Вақт тўхтади" (Time stopped): a 30 s vertical short. Bek, a flat 2D courier, stands in a 3D Tashkent mahalla
// street where a riderless scooter has just crashed into a somsa stand. Time is frozen, rewinds, freezes, then runs,
// and the kazan lid lands on his head. Captions in Uzbek (Cyrillic), no voice.
//
// Two clocks: f (video frame, 30 fps) and tau (story/physics time, s). Bek lives outside tau; the world lives in tau.
export const FPS = 30;
export const TOTAL = 900;
export type V3 = [number, number, number];
export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const smooth = (x: number) => { const u = clamp01(x); return u * u * (3 - 2 * u); };
export const glide = (u: number) => { const x = clamp01(u); return x * x * x * (x * (6 * x - 15) + 10); };
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const lerp3 = (a: V3, b: V3, t: number): V3 => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];

// ---------------- physics clock ----------------
export const TC = 10;            // tau of the crash
export const T_FROZEN = TC + 0.42; // the frozen chaos (opening)
export const T_PRE = TC - 0.75;    // the frozen moment before the crash (scooter on its way)

export type Phase = "stop" | "rewind" | "stop2" | "run";
export const phaseAt = (f: number): Phase => (f < 240 ? "stop" : f < 420 ? "rewind" : f < 600 ? "stop2" : "run");

export const tauAt = (f: number) => {
  if (f < 240) return T_FROZEN;
  if (f < 420) { const u = (f - 240) / 180; return lerp(T_FROZEN, T_PRE, glide(u * 1.15)); }
  if (f < 600) return T_PRE;
  return T_PRE + (f - 600) / FPS; // real time from here on
};
/** tiny drift of frozen things so a freeze never reads as a dead frame */
export const hoverAt = (f: number) => (phaseAt(f) === "run" ? 0 : 1);

// ---------------- layout ----------------
export const BEK: V3 = [0, 0, 0];
export const STAND: V3 = [1.75, 0, -1.9];  // somsa stand (counter centre, ground)
export const COUNTER_Y = 0.95;
export const SCOOTER_Z = -1.05;
export const SCOOTER_V = 3.2;              // m/s, heading +x toward the stand
export const SCOOTER_HIT_X = 0.75;         // scooter nose reaches the counter here at tau = TC
export const HEAD_TOP = 1.47;              // top of Bek's head (m)

// ---------------- cameras ----------------
export type Cam = { pos: V3; look: V3; fov: number; roll: number };
type Key = { f: number; pos: V3; look: V3; fov: number; roll?: number };
const K: Key[] = [
  { f: 0, pos: [0.75, 1.1, 3.7], look: [0.5, 1.0, -0.8], fov: 48, roll: -2.5 },     // hook: low, wide on the frozen chaos
  { f: 90, pos: [0.45, 1.15, 3.4], look: [0.3, 1.0, -0.5], fov: 42, roll: -1 },
  { f: 235, pos: [0.15, 1.2, 3.0], look: [0.15, 0.98, -0.3], fov: 37, roll: 0 },
  { f: 250, pos: [1.6, 1.4, 3.6], look: [0.6, 0.9, -1.4], fov: 42, roll: 2 },            // rewind: wider, see it all go back
  { f: 415, pos: [1.2, 1.35, 3.9], look: [0.4, 0.9, -1.2], fov: 42, roll: 1 },
  { f: 430, pos: [-0.95, 1.25, 4.7], look: [-0.85, 0.8, -0.9], fov: 50, roll: -2 },          // stop2: favour the scooter on the left
  { f: 595, pos: [-0.8, 1.2, 4.2], look: [-0.75, 0.82, -0.85], fov: 48, roll: -1 },
  { f: 600, pos: [0.4, 1.25, 3.6], look: [0.4, 0.95, -0.9], fov: 41, roll: 0 },            // run: wide enough for the crash
  { f: 705, pos: [0.25, 1.25, 3.3], look: [0.2, 1.0, -0.5], fov: 39, roll: 0 },
  { f: 720, pos: [0.05, 1.35, 2.7], look: [0.02, 1.18, -0.2], fov: 36, roll: 0 },           // aftermath close-up
  { f: 900, pos: [0.02, 1.35, 2.25], look: [0.0, 1.2, -0.2], fov: 34, roll: 1.5 },
];
const CUTS = new Set([250, 430, 600, 720]); // hard cuts land on these keys
export const camAt = (f: number): Cam => {
  let i = 0;
  while (i + 1 < K.length && K[i + 1].f <= f) i++;
  const a = K[i], b = K[Math.min(i + 1, K.length - 1)];
  let c: Cam;
  if (a === b || CUTS.has(b.f)) {
    // last key of a shot: hold it (the next key is a hard cut), with a slow push-in so it never freezes
    const k = (f - a.f) * 0.004;
    c = { pos: lerp3(a.pos, a.look, k), look: a.look, fov: a.fov, roll: a.roll ?? 0 };
  } else {
    const t = glide((f - a.f) / (b.f - a.f));
    c = { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll ?? 0, b.roll ?? 0, t) };
  }
  // impact kicks: flip sign every frame, decay over 8 frames
  const kick = (at: number, amp: number) => { const k = f - at; return k >= 0 && k < 8 ? amp * (k % 2 ? -1 : 1) * (1 - k / 8) : 0; };
  const kk = kick(LID_HIT_F, 0.035) + kick(CRASH_F, 0.025);
  c.pos = [c.pos[0] + kk, c.pos[1] + kk * 0.6, c.pos[2]];
  return c;
};
export const CRASH_F = 600 + Math.round((TC - T_PRE) * FPS);     // 623
export const LID_T = TC + 1.25;                                    // lid lands on his head
export const LID_HIT_F = 600 + Math.round((LID_T - T_PRE) * FPS); // 660

/** lens blur (px at 1080 wide) + focus point */
export const dofAt = (f: number): { cInf: number; focus: V3 } => {
  if (f < 250) return { cInf: 15, focus: [0, 1.05, 0] };
  if (f < 430) return { cInf: 8, focus: [0.9, 0.9, -1.3] };
  if (f < 600) return { cInf: 13, focus: [-0.8, 0.9, -0.9] };
  if (f < 720) return { cInf: 10, focus: [0.2, 1.0, -0.4] };
  return { cInf: 17, focus: [0, 1.2, 0] };
};

// ---------------- Bek's acting (outside time) ----------------
export type Expr = "shock" | "nervous" | "look" | "deadpan" | "smirk" | "point" | "squeeze" | "dazed" | "sigh";
export type Arms = "down" | "up" | "point" | "scratch" | "shrug" | "wave";
export type Act = { expr: Expr; arms: Arms; look: number; x: number; bounce: number };
const ACT: { f: number; expr: Expr; arms: Arms; look: number; x?: number }[] = [
  { f: 0, expr: "shock", arms: "up", look: 0 },
  { f: 70, expr: "look", arms: "down", look: 1 },     // looks right at the stand
  { f: 120, expr: "nervous", arms: "scratch", look: 0 },
  { f: 175, expr: "deadpan", arms: "down", look: 0 },
  { f: 250, expr: "look", arms: "down", look: 1 },     // rewind: watches it go back
  { f: 330, expr: "smirk", arms: "down", look: 1 },
  { f: 430, expr: "look", arms: "down", look: -1 },
  { f: 470, expr: "deadpan", arms: "point", look: -1 }, // "the culprit"
  { f: 540, expr: "smirk", arms: "shrug", look: 0 },    // "no rider"
  { f: 600, expr: "smirk", arms: "wave", look: 0 },     // "alright, go"
  { f: 625, expr: "shock", arms: "up", look: 1 },
  { f: LID_HIT_F, expr: "squeeze", arms: "up", look: 0 },
  { f: LID_HIT_F + 14, expr: "dazed", arms: "down", look: 0 },
  { f: 735, expr: "deadpan", arms: "down", look: 0 },
  { f: 815, expr: "sigh", arms: "down", look: 0 },
  { f: 850, expr: "deadpan", arms: "shrug", look: 0 },
];
export const actAt = (f: number): Act => {
  let a = ACT[0];
  for (const k of ACT) if (k.f <= f) a = k;
  // a small squash-bounce on every pose change (anticipation of animation)
  const since = f - a.f;
  const bounce = since < 6 ? Math.sin((since / 6) * Math.PI) * 0.04 : 0;
  return { expr: a.expr, arms: a.arms, look: a.look, x: a.x ?? 0, bounce };
};
const BLINKS = [40, 102, 160, 214, 300, 377, 455, 520, 580, 700, 760, 830, 880];
export const blinkAt = (f: number) => BLINKS.some((b) => f >= b && f < b + 4);

// ---------------- captions (Uzbek, Cyrillic) ----------------
// each word: [start frame, text]; a line stays until the next line starts or `end`
export type Line = { a: number; b: number; words: [number, string][] };
const W = (a: number, b: number, text: string, every = 7): Line => {
  const ws = text.split(" ");
  return { a, b, words: ws.map((w, i) => [a + i * every, w] as [number, string]) };
};
export const LINES: Line[] = [
  W(8, 52, "Тўхта!"),
  W(56, 112, "Вақт тўхтади."),
  W(118, 176, "Самсалар ҳавода қотиб қолди."),
  W(180, 238, "Улар менинг буюртмам эди."),
  W(262, 330, "Бир сония орқага..."),
  W(336, 410, "Ҳаммаси жойида эди."),
  W(440, 512, "Айбдор — мана шу скутер."),
  W(516, 590, "Ҳайдовчиси ҳам йўқ."),
  W(604, 622, "Майли, юр."),
  W(LID_HIT_F + 6, 708, "Вой."),
  W(740, 806, "Четга чиқишим керак эди."),
  W(828, 896, "Ош бўлсин."),
];
export const BADGES: { a: number; b: number; text: string; color: string; icon: string }[] = [
  { a: 0, b: 240, text: "ВАҚТ ТЎХТАДИ", color: "#e6492d", icon: "❚❚" },
  { a: 240, b: 420, text: "ВАҚТ ОРҚАГА", color: "#2f6fe4", icon: "◀◀" },
  { a: 420, b: 600, text: "ВАҚТ ТЎХТАДИ", color: "#e6492d", icon: "❚❚" },
  { a: 600, b: 720, text: "ВАҚТ ЮРДИ", color: "#1fa25a", icon: "▶" },
];

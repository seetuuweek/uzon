// Timeline and cameras for the Mio clip (6 s, 30 fps, 1080x1920).
//  shot 1  f   0- 29  crash-zoom on the torn manga page, a flat hand pushes out of the paper
//  shot 2  f  30-128  MCU of Mio in the rain, she says her line (voice 1.25-4.10 s)
//  shot 3  f 129-149  she turns sideways into a paper-thin line and back (same set-up, continuous)
//  shot 4  f 150-179  whip-pan right with motion blur, lands on the glowing convenience store
import mouthData from "./mouth.json";

export const FPS = 30;
export const TOTAL = 180;
export type V3 = [number, number, number];

export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const smooth = (x: number) => { const u = clamp01(x); return u * u * (3 - 2 * u); };
export const glide = (u: number) => { const x = clamp01(u); return x * x * x * (x * (6 * x - 15) + 10); };
export const easeOut = (u: number, p = 4) => 1 - (1 - clamp01(u)) ** p;
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const lerp3 = (a: V3, b: V3, t: number): V3 => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];

export const PAGE: V3 = [0.42, 0.012, 1.05];  // manga page on the asphalt, in front of where Mio will stand
export const MIO: V3 = [0, 0, 0];             // Mio's feet
export const STORE_LOOK: V3 = [5.6, 2.0, -8.6]; // the convenience store front (right side of the street)

export const shotOf = (f: number) => (f < 30 ? 1 : f < 129 ? 2 : f < 150 ? 3 : 4);

export type Cam = { pos: V3; look: V3; fov: number; roll: number };

const MCU_POS: V3 = [0.12, 1.36, 1.95];
const MCU_LOOK: V3 = [0.0, 1.30, 0.0];

export const camAt = (f: number): Cam => {
  if (f < 30) {
    // crash-zoom: 6 frames slam in from high/wide, then a slow creep while the hand rises
    const u = easeOut(f / 7, 3);
    const pos = lerp3([PAGE[0] + 0.25, 2.6, PAGE[2] + 2.3], [PAGE[0] + 0.1, 0.95, PAGE[2] + 0.72], u);
    const creep = clamp01((f - 7) / 23) * 0.06;
    pos[1] -= creep; pos[2] -= creep * 0.8;
    return { pos, look: [PAGE[0], 0.06 + 0.06 * clamp01((f - 8) / 20), PAGE[2] - 0.02], fov: lerp(50, 30, u), roll: lerp(-6, -2.5, u) };
  }
  if (f < 150) {
    // one held MCU that keeps creeping in (0.2 %/frame), a touch more on "real"
    const t = (f - 30) / 120;
    const push = t * 0.22 + 0.06 * smooth((f - 108) / 14);
    const pos = lerp3(MCU_POS, MCU_LOOK, push * 0.35);
    return { pos, look: MCU_LOOK, fov: 30, roll: 1.2 - t * 0.8 };
  }
  // whip-pan: yaw from Mio to the store; the blur comes from panSpeed() in the post
  const u = glide((f - 150) / 9);
  const settle = 0.03 * Math.sin(clamp01((f - 159) / 10) * Math.PI) * (1 - clamp01((f - 159) / 10));
  const base: V3 = [MCU_POS[0] + (MCU_LOOK[0] - MCU_POS[0]) * 0.1, MCU_POS[1], MCU_POS[2] + (MCU_LOOK[2] - MCU_POS[2]) * 0.1];
  const a0 = Math.atan2(MCU_LOOK[0] - base[0], -(MCU_LOOK[2] - base[2]));
  const a1 = Math.atan2(STORE_LOOK[0] - base[0], -(STORE_LOOK[2] - base[2]));
  const a = lerp(a0, a1, u) + settle;
  const r = 4;
  const ly = lerp(MCU_LOOK[1], STORE_LOOK[1], u);
  const creep = clamp01((f - 160) / 20) * 0.08;
  return { pos: [base[0] + Math.sin(a) * creep, base[1], base[2] - Math.cos(a) * creep], look: [base[0] + Math.sin(a) * r, ly, base[2] - Math.cos(a) * r], fov: 32, roll: lerp(0.4, -3, u) };
};

/** horizontal pan speed in screen widths per frame, drives the directional motion blur */
export const panSpeed = (f: number) => {
  if (f < 150) return 0;
  const yaw = (g: number) => { const c = camAt(g); return Math.atan2(c.look[0] - c.pos[0], -(c.look[2] - c.pos[2])); };
  const d = yaw(f) - yaw(f - 1);
  const hfov = 2 * Math.atan(Math.tan((32 * Math.PI) / 360) * (1080 / 1920));
  return d / hfov;
};

/** lens blur per frame: circle of confusion at infinity (px at 1080 wide) and focus distance (m) */
export const dofAt = (f: number): { cInf: number; focus: V3 } => {
  if (f < 30) return { cInf: 15, focus: [PAGE[0], 0.05, PAGE[2]] };
  if (f < 150) return { cInf: 13, focus: [0, 1.42, 0.05] };
  // after the pan the store is "blurred glowing": keep the focus near (on the rain) so the store stays soft
  return { cInf: 12 + 6 * smooth((f - 150) / 10), focus: [1.0, 1.6, 0.6] };
};

/** Mio's yaw (rad) for the paper-thin turn, 4.3-5.0 s */
export const mioYaw = (f: number) => {
  if (f < 129 || f >= 150) return 0;
  const k = f - 129; // 0..20
  const out = smooth(k / 6), back = smooth((k - 13) / 7);
  return (Math.PI / 2 - 0.035) * (out - back);
};

/** the flat hand rising out of the page in shot 1 (m above the page) */
export const handRise = (f: number) => (f < 9 ? -0.28 : -0.28 + 0.3 * easeOut((f - 9) / 16, 3));

const MOUTH: number[] = (mouthData as { mouth: number[] }).mouth;
export const mouthAt = (f: number) => MOUTH[f] ?? 0;
export const VOICE_T0 = (mouthData as { t0: number }).t0;

// blinks: every 0.5-2.3 s, 4 frames; never on a talking frame peak
const BLINKS = [36, 88, 131, 168];
export const blinkAt = (f: number) => BLINKS.some((b) => f >= b && f < b + 4);

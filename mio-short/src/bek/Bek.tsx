// "Вақт тўхтади": world (three.js) + post (lens blur, bloom, tone map, finish) + HTML captions and time badge.
import React, { useMemo } from "react";
import * as THREE from "three";
import { AbsoluteFill, Audio, continueRender, delayRender, interpolate, staticFile, useCurrentFrame, spring, useVideoConfig } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { EffectComposer } from "@react-three/postprocessing";
import { BlendFunction, BloomEffect, ToneMappingEffect, ToneMappingMode } from "postprocessing";
import { World } from "./world";
import { LensBlur } from "../mio/lensblur";
import { FinishEffect } from "./post";
import { TOTAL, dofAt, phaseAt, LINES, BADGES } from "./story";

// Montserrat 900, served locally (the render browser cannot reach the font CDN). Uzbek needs cyrillic-ext (ў қ ғ ҳ).
const fontFamily = "BekMont";
const FONT_FILES: [string, string][] = [
  ["m900-latin.woff2", "U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+2000-206F, U+20AC, U+2122, U+2212, U+25B6, U+25C0, U+275A"],
  ["m900-cyr.woff2", "U+0301, U+0400-045F, U+0490-0491, U+04B0-04B1, U+2116"],
  ["m900-cyrext.woff2", "U+0460-052F, U+1C80-1C8A, U+20B4, U+2DE0-2DFF, U+A640-A69F, U+FE2E-FE2F"],
];
if (typeof document !== "undefined") {
  const h = delayRender("font");
  Promise.all(FONT_FILES.map(([file, range]) => {
    const ff = new FontFace(fontFamily, `url(${staticFile("fonts/" + file)}) format("woff2")`, { weight: "900", unicodeRange: range });
    document.fonts.add(ff); return ff.load();
  })).then(() => continueRender(h), (e) => { console.error(e); continueRender(h); });
}
export const BEK_FRAMES = TOTAL;
const fwd = new THREE.Vector3(), fpt = new THREE.Vector3();

const Inner: React.FC = () => {
  const f = useCurrentFrame();
  const { camera, scene, gl } = useThree();
  const world = useMemo(() => new World(), []);
  const fx = useMemo(() => ({
    lens: new LensBlur({ maxCoC: 26, nearScale: 1.2 }),
    bloom: new BloomEffect({ blendFunction: BlendFunction.ADD, intensity: 0.35, luminanceThreshold: 1.0, luminanceSmoothing: 0.2, mipmapBlur: true, levels: 6, radius: 0.6 }),
    tone: new ToneMappingEffect({ mode: ToneMappingMode.NEUTRAL }),
    fin: new FinishEffect(),
  }), []);
  useMemo(() => { gl.shadowMap.enabled = true; gl.shadowMap.type = THREE.PCFSoftShadowMap; scene.fog = new THREE.Fog(0xb9d4ef, 18, 120); }, [gl, scene]);
  const cam = camera as THREE.PerspectiveCamera;
  world.update(f, cam);
  const d = dofAt(f);
  cam.getWorldDirection(fwd); fpt.set(...d.focus);
  fx.lens.focus = Math.max(0.3, fpt.sub(cam.position).dot(fwd)); fx.lens.cInf = d.cInf;
  const ph = phaseAt(f);
  fx.fin.rewind = ph === "rewind" ? Math.min(1, (f - 240) / 6, (420 - f) / 6) : 0;
  fx.fin.seed = f;
  return (
    <>
      <primitive object={world.root} dispose={null} />
      <EffectComposer multisampling={4}>
        <primitive object={fx.lens.pre} dispose={null} />
        <primitive object={fx.lens.main} dispose={null} />
        <primitive object={fx.bloom} dispose={null} />
        <primitive object={fx.tone} dispose={null} />
        <primitive object={fx.fin} dispose={null} />
      </EffectComposer>
    </>
  );
};

const stroke = "0 0 0 #000";
const Captions: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const line = LINES.find((l) => f >= l.a && f < l.b);
  if (!line) return null;
  const shown = line.words.filter(([a]) => f >= a);
  const last = shown.length - 1;
  return (
    <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 430 }}>
      <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "center", gap: "0 22px", maxWidth: 900, fontFamily, fontWeight: 900, fontSize: 92, lineHeight: 1.12, textAlign: "center" }}>
        {shown.map(([a, w], i) => {
          const s = spring({ frame: f - a, fps, config: { damping: 12, stiffness: 220, mass: 0.6 } });
          return (
            <span key={i} style={{ display: "inline-block", transform: `scale(${0.6 + 0.4 * s})`, color: i === last ? "#ffd23c" : "#ffffff",
              WebkitTextStroke: "14px #101014", paintOrder: "stroke fill", textShadow: `0 8px 0 rgba(0,0,0,0.35)${stroke ? "" : ""}` }}>{w}</span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

const Badge: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const b = BADGES.find((x) => f >= x.a && f < x.b);
  if (!b) return null;
  const s = spring({ frame: f - b.a, fps, config: { damping: 11, stiffness: 200 } });
  const out = interpolate(f, [b.b - 6, b.b], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const blinkOn = b.icon === "❚❚" ? 1 : 0.75 + 0.25 * Math.round((Math.sin(f * 0.5) + 1) / 2);
  return (
    <AbsoluteFill style={{ alignItems: "center", paddingTop: 150 }}>
      <div style={{ transform: `scale(${s * out})`, display: "flex", alignItems: "center", gap: 18, background: b.color, border: "7px solid #ffffff", borderRadius: 60,
        padding: "16px 40px", boxShadow: "0 10px 0 rgba(0,0,0,0.28)", fontFamily, fontWeight: 900, fontSize: 52, color: "#fff", letterSpacing: 2 }}>
        <span style={{ fontSize: 44, opacity: blinkOn }}>{b.icon}</span>{b.text}
      </div>
    </AbsoluteFill>
  );
};

export const BekShort: React.FC = () => (
  <AbsoluteFill style={{ background: "#9cc6ee" }}>
    <ThreeCanvas width={1080} height={1920} shadows gl={{ antialias: false, stencil: false, toneMappingExposure: 1.0 }} camera={{ fov: 40, near: 0.05, far: 600 }}>
      <Inner />
    </ThreeCanvas>
    <Badge />
    <Captions />
    <Audio src={staticFile("bek_mix.wav")} />
  </AbsoluteFill>
);

// Mio clip: one three.js world posed per frame from story.ts.
// Post chain: lens blur pre + main (thin-lens DOF, dofAt) -> bloom (emissive only) -> NEUTRAL tone map -> pan blur + grade.
import React, { useMemo } from "react";
import * as THREE from "three";
import { AbsoluteFill, Audio, staticFile, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { EffectComposer } from "@react-three/postprocessing";
import { BlendFunction, BloomEffect, ToneMappingEffect, ToneMappingMode } from "postprocessing";
import { World } from "./world";
import { LensBlur } from "./lensblur";
import { PanBlurEffect } from "./panblur";
import { TOTAL, dofAt, panSpeed } from "./story";

export const MIO_FRAMES = TOTAL;

const makeBloom = () => {
  const b = new BloomEffect({ blendFunction: BlendFunction.ADD, intensity: 0.75, luminanceThreshold: 0.9, luminanceSmoothing: 0.25, mipmapBlur: true, levels: 6, radius: 0.65 });
  const mip = b.mipmapBlurPass;
  const setSize = mip.setSize.bind(mip);
  mip.setSize = (w: number, h: number) => setSize(Math.round((1920 * w) / Math.max(h, 1)), 1920);
  return b;
};
const fwd = new THREE.Vector3(), fpt = new THREE.Vector3();

const Inner: React.FC = () => {
  const f = useCurrentFrame();
  const { camera, scene } = useThree();
  const world = useMemo(() => new World(), []);
  const fx = useMemo(() => ({
    lens: new LensBlur({ maxCoC: 24, nearScale: 1.2 }),
    bloom: makeBloom(),
    tone: new ToneMappingEffect({ mode: ToneMappingMode.NEUTRAL }),
    pan: new PanBlurEffect(),
  }), []);
  useMemo(() => { scene.fog = new THREE.FogExp2(0x1a1830, 0.035); scene.background = new THREE.Color(0x0b0b18); }, [scene]);
  const cam = camera as THREE.PerspectiveCamera;
  world.update(f, cam);
  const d = dofAt(f);
  cam.getWorldDirection(fwd);
  fpt.set(...d.focus);
  fx.lens.focus = Math.max(0.3, fpt.sub(cam.position).dot(fwd));
  fx.lens.cInf = d.cInf;
  fx.pan.amount = Math.min(0.35, Math.abs(panSpeed(f)) * 0.9);
  return (
    <>
      <primitive object={world.root} dispose={null} />
      <EffectComposer multisampling={4}>
        <primitive object={fx.lens.pre} dispose={null} />
        <primitive object={fx.lens.main} dispose={null} />
        <primitive object={fx.bloom} dispose={null} />
        <primitive object={fx.tone} dispose={null} />
        <primitive object={fx.pan} dispose={null} />
      </EffectComposer>
    </>
  );
};

export const MioShort: React.FC = () => (
  <AbsoluteFill style={{ background: "#0b0b18" }}>
    <ThreeCanvas width={1080} height={1920} gl={{ antialias: false, stencil: false, toneMappingExposure: 1.0 }} camera={{ fov: 30, near: 0.05, far: 900 }}>
      <Inner />
    </ThreeCanvas>
    <Audio src={staticFile("mix.wav")} />
  </AbsoluteFill>
);

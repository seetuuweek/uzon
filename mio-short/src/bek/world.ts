// The 3D world: a sunny Tashkent mahalla street. Real lighting with soft sun shadows, painted PBR-ish materials,
// a somsa stand with a tandir and a kazan, a riderless scooter, flying food that obeys story time (tau).
// Bek is a flat Canvas2D card that casts a real shadow but is never shaded by the scene.
import * as THREE from "three";
import { road, tiles, wall, gate, planks, awning, clay, paxta, somsa, non, cloud, leaves, bark, tileDome, rng } from "./paint";
import { bekTex, W as BW, H as BH, FEET, UNIT } from "./bek";
import { STAND, COUNTER_Y, SCOOTER_Z, SCOOTER_V, SCOOTER_HIT_X, HEAD_TOP, TC, LID_T, FPS, V3, camAt, tauAt, actAt, blinkAt, hoverAt, clamp01, smooth } from "./story";

const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
const std = (p: THREE.MeshStandardMaterialParameters) => new THREE.MeshStandardMaterial({ roughness: 0.8, ...p });
const G = -9.8;

const shadowy = <T extends THREE.Object3D>(o: T, cast = true, recv = true) => { o.traverse((c) => { if ((c as THREE.Mesh).isMesh) { c.castShadow = cast; c.receiveShadow = recv; } }); return o; };

// ---------------- props ----------------
const somsaGeo = (() => { // a puffy triangle pastry
  const g = new THREE.ConeGeometry(0.075, 0.05, 3, 1); g.rotateX(Math.PI); g.scale(1, 1, 1);
  const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const y = p.getY(i); p.setY(i, y * 0.6 + 0.012); }
  g.computeVertexNormals();
  const top = new THREE.SphereGeometry(0.06, 12, 8, 0, Math.PI * 2, 0, Math.PI / 2); top.scale(1, 0.38, 0.85);
  return [g, top] as const;
})();
const makeSomsa = () => {
  const m = std({ map: somsa(), roughness: 0.55 });
  const grp = new THREE.Group();
  const a = new THREE.Mesh(somsaGeo[1], m); grp.add(a);
  const b = new THREE.Mesh(new THREE.SphereGeometry(0.062, 3, 2), m); b.scale.set(1.05, 0.25, 1.05); b.position.y = 0.002; grp.add(b);
  return shadowy(grp);
};
const makeNon = () => shadowy(new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.15, 0.035, 28), [std({ color: 0xb87436 }), std({ map: non(), roughness: 0.6 }), std({ color: 0xa36a33 })]));
const makePiyola = () => {
  const pts: THREE.Vector2[] = [V(0.0, 0, 0), V(0.025, 0, 0), V(0.03, 0.006, 0), V(0.05, 0.045, 0), V(0.047, 0.047, 0), V(0.026, 0.009, 0)].map((v) => new THREE.Vector2(v.x, v.y));
  return shadowy(new THREE.Mesh(new THREE.LatheGeometry(pts, 24), std({ map: paxta(), roughness: 0.25, side: THREE.DoubleSide })));
};
const makeTeapot = () => {
  const grp = new THREE.Group(); const m = std({ map: paxta(), roughness: 0.25 });
  const body = new THREE.Mesh(new THREE.SphereGeometry(0.085, 20, 14), m); body.scale.set(1, 0.85, 1); grp.add(body);
  const lid = new THREE.Mesh(new THREE.SphereGeometry(0.04, 12, 8, 0, Math.PI * 2, 0, Math.PI / 2), m); lid.position.y = 0.068; grp.add(lid);
  const spout = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.018, 0.1, 8), m); spout.position.set(0.09, 0.02, 0); spout.rotation.z = -0.9; grp.add(spout);
  const handle = new THREE.Mesh(new THREE.TorusGeometry(0.04, 0.008, 6, 12, Math.PI), std({ color: 0x1e4fb0 })); handle.position.set(-0.085, 0.01, 0); handle.rotation.z = Math.PI / 2; grp.add(handle);
  return shadowy(grp);
};
const makeLid = () => { // the wooden kazan lid with a knob
  const grp = new THREE.Group(); const m = std({ map: planks(), color: 0xd0a070, roughness: 0.7 });
  const disc = new THREE.Mesh(new THREE.CylinderGeometry(0.24, 0.24, 0.035, 32), m); grp.add(disc);
  const knob = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.04, 0.06, 12), std({ color: 0x6b3d1f })); knob.position.y = 0.045; grp.add(knob);
  return shadowy(grp);
};

const makeScooter = () => {
  const grp = new THREE.Group();
  const blue = std({ color: 0x2f8fd8, roughness: 0.35, metalness: 0.1 }), white = std({ color: 0xf2f4f7, roughness: 0.35 }), dark = std({ color: 0x222428, roughness: 0.6 }), chrome = std({ color: 0xcfd3d8, metalness: 0.9, roughness: 0.25 });
  const wheel = (x: number) => { const w = new THREE.Mesh(new THREE.TorusGeometry(0.17, 0.06, 10, 24), dark); w.position.set(x, 0.23, 0); grp.add(w); const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.09, 0.1, 16), chrome); hub.rotation.x = Math.PI / 2; hub.position.set(x, 0.23, 0); grp.add(hub); return w; };
  const wf = wheel(0.55), wb = wheel(-0.5);
  const body = new THREE.Mesh(new THREE.CapsuleGeometry(0.2, 0.55, 6, 14), blue); body.rotation.z = Math.PI / 2; body.position.set(-0.25, 0.5, 0); body.scale.set(1, 1, 0.9); grp.add(body);
  const floor = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.08, 0.32), white); floor.position.set(0.15, 0.32, 0); grp.add(floor);
  const front = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.7, 0.36), blue); front.position.set(0.48, 0.62, 0); front.rotation.z = -0.25; grp.add(front);
  const fork = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 0.5, 8), chrome); fork.position.set(0.56, 0.42, 0); fork.rotation.z = -0.25; grp.add(fork);
  const bar = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.62, 8), chrome); bar.rotation.x = Math.PI / 2; bar.position.set(0.58, 1.02, 0); grp.add(bar);
  const lamp = new THREE.Mesh(new THREE.SphereGeometry(0.07, 14, 10), new THREE.MeshStandardMaterial({ color: 0xfff6d8, emissive: 0xfff2c0, emissiveIntensity: 0.6 })); lamp.position.set(0.66, 0.92, 0); grp.add(lamp);
  const seat = new THREE.Mesh(new THREE.CapsuleGeometry(0.1, 0.35, 4, 10), dark); seat.rotation.z = Math.PI / 2; seat.position.set(-0.28, 0.74, 0); seat.scale.set(0.7, 1, 1.1); grp.add(seat);
  const box = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.38, 0.42), std({ color: 0xffc93c, roughness: 0.5 })); box.position.set(-0.6, 1.0, 0); grp.add(box);
  const stripe = new THREE.Mesh(new THREE.BoxGeometry(0.43, 0.06, 0.43), white); stripe.position.set(-0.6, 1.0, 0); grp.add(stripe);
  return { grp: shadowy(grp), wheels: [wf, wb] };
};

// ---------------- flying things (story time) ----------------
type Fly = { obj: THREE.Object3D; p0: V3; r0: V3; v: V3; w: V3; radius: number; onHead?: V3; tHead?: number };

export class World {
  root = new THREE.Group();
  sun: THREE.DirectionalLight;
  private bek: THREE.Mesh;
  private bekMat: THREE.MeshBasicMaterial;
  private bekDepth: THREE.MeshDepthMaterial;
  private scooter: ReturnType<typeof makeScooter>;
  private fly: Fly[] = [];
  private crumbs: THREE.InstancedMesh;
  private crumbSeed: Float32Array;
  private dust: THREE.InstancedMesh;
  private counter: THREE.Group;

  constructor() {
    const R = this.root, r = rng(9);

    // sky dome + painted clouds
    R.add(new THREE.Mesh(new THREE.SphereGeometry(300, 32, 16), new THREE.ShaderMaterial({
      side: THREE.BackSide, depthWrite: false, fog: false,
      vertexShader: `varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }`,
      fragmentShader: `varying vec3 vP; void main(){ float h = clamp(vP.y,0.0,1.0); vec3 top = vec3(0.13,0.42,0.86), hor = vec3(0.70,0.84,0.97);
        gl_FragColor = vec4(mix(hor, top, pow(smoothstep(0.0,0.6,h),0.8)), 1.0); }`,
    })));
    for (let k = 0; k < 7; k++) {
      const c = new THREE.Mesh(new THREE.PlaneGeometry(26, 13), new THREE.MeshBasicMaterial({ map: cloud(k), transparent: true, depthWrite: false, fog: false, color: new THREE.Color(1.05, 1.05, 1.05) }));
      const a = -0.9 + k * 0.33; c.position.set(Math.sin(a) * 120, 30 + r() * 25, -Math.cos(a) * 120); c.lookAt(0, c.position.y * 0.6, 0); R.add(c);
    }

    // light: warm sun from the front-left, cool sky fill
    R.add(new THREE.HemisphereLight(0xbfdcff, 0x8a7458, 1.25));
    this.sun = new THREE.DirectionalLight(0xfff0d8, 3.1);
    this.sun.position.set(-6, 9, 7); this.sun.target.position.set(0.5, 0, -1.5);
    this.sun.castShadow = true;
    this.sun.shadow.mapSize.set(2048, 2048);
    const sc = this.sun.shadow.camera; sc.left = -7; sc.right = 7; sc.top = 7; sc.bottom = -7; sc.near = 1; sc.far = 30;
    this.sun.shadow.bias = -0.0004; this.sun.shadow.normalBias = 0.02; this.sun.shadow.radius = 4;
    R.add(this.sun, this.sun.target);

    // ground: road + sidewalks
    const rd = road(); rd.repeat.set(1, 2);
    const ground = new THREE.Mesh(new THREE.PlaneGeometry(9, 60), std({ map: rd, roughness: 0.9 }));
    ground.rotation.x = -Math.PI / 2; ground.position.set(0, 0, -15); ground.receiveShadow = true; R.add(ground);
    const tl = tiles(); tl.repeat.set(3, 40);
    for (const s of [-1, 1]) {
      const walk = new THREE.Mesh(new THREE.BoxGeometry(3, 0.15, 60), std({ map: tl, roughness: 0.85 }));
      walk.position.set(s * 6, 0.075, -15); walk.receiveShadow = true; R.add(walk);
      const curb = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.18, 60), std({ color: 0xd8d4cc })); curb.position.set(s * 4.5, 0.09, -15); shadowy(curb); R.add(curb);
    }
    // houses behind the stand (back of the scene) and on the left
    const walls = ["#efe2c8", "#f2d2b0", "#f7f2e6", "#e9c9a5", "#f0dcc0"];
    const house = (x: number, z: number, w: number, h: number, ry: number, k: number) => {
      const t = wall(`${k}`, walls[k % walls.length], w, h, Math.max(1, Math.round(w / 2.6)));
      const m = std({ map: t, roughness: 0.95 });
      const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, 4), [std({ color: walls[k % walls.length] }), std({ color: walls[k % walls.length] }), std({ color: 0x9a8a78 }), std({ color: 0x9a8a78 }), m, m]);
      b.position.set(x, h / 2, z); b.rotation.y = ry; shadowy(b); R.add(b);
      const roof = new THREE.Mesh(new THREE.BoxGeometry(w + 0.3, 0.18, 4.3), std({ color: 0x8a8f96, roughness: 0.6, metalness: 0.3 })); roof.position.set(x, h + 0.09, z); roof.rotation.y = ry; shadowy(roof); R.add(roof);
    };
    let x = -12; let k = 0;
    while (x < 14) { const w = 4 + r() * 3.5; house(x + w / 2, -6.5, w, 3.4 + r() * 2.6, 0, k++); x += w + 0.1; }
    for (let z = -2; z > -40; z -= 6) house(-8.2, z, 5.6, 3.2 + r() * 2, Math.PI / 2, k++);
    for (let z = 4; z > -40; z -= 7) house(9.2, z, 6.5, 3.6 + r() * 2.2, -Math.PI / 2, k++);
    // blue gates in the back wall
    for (const gx of [-3.6, 5.2]) { const gt = new THREE.Mesh(new THREE.PlaneGeometry(2.2, 2.6), std({ map: gate(), roughness: 0.4, metalness: 0.4 })); gt.position.set(gx, 1.3, -4.48); gt.receiveShadow = true; R.add(gt); }
    // a turquoise dome + minaret far away (reads as Tashkent through the blur)
    const dome = new THREE.Mesh(new THREE.SphereGeometry(5, 32, 16, 0, Math.PI * 2, 0, Math.PI / 2), std({ map: tileDome(), roughness: 0.3, metalness: 0.2 }));
    dome.scale.set(1, 1.25, 1); dome.position.set(-6, 9, -38); R.add(dome);
    const drum = new THREE.Mesh(new THREE.CylinderGeometry(5.1, 5.1, 3.5, 32), std({ color: 0xd9c7a5 })); drum.position.set(-6, 7.2, -38); R.add(drum);
    const minaret = new THREE.Mesh(new THREE.CylinderGeometry(0.9, 1.3, 22, 20), std({ color: 0xcfb48a })); minaret.position.set(8, 11, -42); R.add(minaret);
    const mtop = new THREE.Mesh(new THREE.CylinderGeometry(1.5, 1.0, 1.8, 20), std({ map: tileDome() })); mtop.position.set(8, 22.5, -42); R.add(mtop);
    // chinar trees
    const tree = (tx: number, tz: number, s: number) => {
      const trunk = new THREE.Mesh(new THREE.CylinderGeometry(0.18 * s, 0.28 * s, 4 * s, 10), std({ map: bark() })); trunk.position.set(tx, 2 * s, tz); shadowy(trunk); R.add(trunk);
      const lm = std({ map: leaves(), roughness: 0.9 });
      for (let i = 0; i < 7; i++) { const b = new THREE.Mesh(new THREE.IcosahedronGeometry((1.1 + r() * 0.8) * s, 1), lm); b.position.set(tx + (r() - 0.5) * 2.2 * s, (4.2 + r() * 1.6) * s, tz + (r() - 0.5) * 2 * s); shadowy(b); R.add(b); }
    };
    tree(-5.6, -3.2, 1.2); tree(6.4, -2.0, 1.1); tree(-6.2, -14, 1.3); tree(6.8, -16, 1.2);

    // bunting across the street: blue / white / green triangles
    const flagCols = [0x1e8fd8, 0xffffff, 0x1fa25a];
    for (const bz of [-2.6, -7.5]) {
      const a = V(-5, 4.4, bz), b = V(6, 4.6, bz + 0.6);
      const pts: THREE.Vector3[] = [];
      for (let i = 0; i <= 30; i++) { const t = i / 30; const p = a.clone().lerp(b, t); p.y -= 0.9 * 4 * t * (1 - t); pts.push(p); }
      const curve = new THREE.CatmullRomCurve3(pts);
      R.add(new THREE.Mesh(new THREE.TubeGeometry(curve, 40, 0.012, 4), std({ color: 0x333333 })));
      for (let i = 0; i < 26; i++) {
        const p = curve.getPoint((i + 0.5) / 26);
        const tri = new THREE.Mesh(new THREE.BufferGeometry().setFromPoints([V(-0.17, 0, 0), V(0.17, 0, 0), V(0, -0.42, 0)]), std({ color: flagCols[i % 3], side: THREE.DoubleSide, roughness: 0.7 }));
        tri.geometry.computeVertexNormals(); tri.position.copy(p); tri.rotation.y = 0.05 + (i % 2) * 0.1; tri.rotation.x = 0.1; shadowy(tri); R.add(tri);
      }
    }

    // ---------------- the somsa stand ----------------
    this.counter = new THREE.Group();
    const pk = planks();
    const counter = new THREE.Mesh(new THREE.BoxGeometry(2.0, COUNTER_Y, 0.8), std({ map: pk, roughness: 0.75 }));
    counter.position.set(0, COUNTER_Y / 2, 0); this.counter.add(counter);
    const top = new THREE.Mesh(new THREE.BoxGeometry(2.1, 0.05, 0.9), std({ color: 0x7a4a26, roughness: 0.6 })); top.position.set(0, COUNTER_Y + 0.025, 0); this.counter.add(top);
    for (const px of [-0.98, 0.98]) { const post = new THREE.Mesh(new THREE.BoxGeometry(0.08, 2.4, 0.08), std({ color: 0x6b3d1f })); post.position.set(px, 1.2, -0.36); this.counter.add(post); }
    const aw = new THREE.Mesh(new THREE.PlaneGeometry(2.4, 1.0), std({ map: awning(), transparent: true, alphaTest: 0.5, side: THREE.DoubleSide, roughness: 0.7 }));
    aw.position.set(0, 2.25, 0.05); aw.rotation.x = -1.05; this.counter.add(aw);
    // tray with somsas that stay (decor), tandir and kazan beside the counter
    const tray = new THREE.Mesh(new THREE.CylinderGeometry(0.32, 0.3, 0.03, 28), std({ color: 0xb8bcc2, metalness: 0.8, roughness: 0.3 })); tray.position.set(-0.45, COUNTER_Y + 0.065, 0.05); this.counter.add(tray);
    for (let i = 0; i < 5; i++) { const s = makeSomsa(); s.position.set(-0.45 + Math.cos(i * 1.3) * 0.18, COUNTER_Y + 0.1, 0.05 + Math.sin(i * 1.3) * 0.15); s.rotation.y = i; this.counter.add(s); }
    const tandir = new THREE.Mesh(new THREE.SphereGeometry(0.62, 28, 16, 0, Math.PI * 2, 0, Math.PI * 0.62), std({ map: clay(), roughness: 0.95 }));
    tandir.scale.set(1, 1.15, 1); tandir.position.set(1.55, 0.35, -0.15); this.counter.add(tandir);
    const tbase = new THREE.Mesh(new THREE.CylinderGeometry(0.66, 0.72, 0.36, 24), std({ map: clay(), color: 0xc08a66 })); tbase.position.set(1.55, 0.18, -0.15); this.counter.add(tbase);
    const mouth = new THREE.Mesh(new THREE.CircleGeometry(0.2, 20), new THREE.MeshBasicMaterial({ color: 0x1a0c06 })); mouth.rotation.x = -Math.PI / 2; mouth.position.set(1.55, 0.35 + 0.62 * 1.15 * Math.cos(Math.PI * 0.62) * -1 + 0.005, -0.15); this.counter.add(mouth);
    const glowIn = new THREE.Mesh(new THREE.CircleGeometry(0.12, 16), new THREE.MeshBasicMaterial({ color: new THREE.Color(2.2, 0.8, 0.2) })); glowIn.rotation.x = -Math.PI / 2; glowIn.position.copy(mouth.position).add(V(0, 0.002, 0)); this.counter.add(glowIn);
    const kazanStand = new THREE.Mesh(new THREE.CylinderGeometry(0.34, 0.38, 0.55, 16, 1, true), std({ color: 0x3a3330, side: THREE.DoubleSide })); kazanStand.position.set(-1.45, 0.28, 0.25); this.counter.add(kazanStand);
    const kazan = new THREE.Mesh(new THREE.SphereGeometry(0.36, 24, 12, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2), std({ color: 0x1d1c1e, roughness: 0.5, metalness: 0.6, side: THREE.DoubleSide })); kazan.position.set(-1.45, 0.82, 0.25); this.counter.add(kazan);
    const plov = new THREE.Mesh(new THREE.CircleGeometry(0.33, 24), std({ color: 0xe0a352, roughness: 0.8 })); plov.rotation.x = -Math.PI / 2; plov.position.set(-1.45, 0.78, 0.25); this.counter.add(plov);
    this.counter.position.set(...STAND);
    shadowy(this.counter); R.add(this.counter);

    // ---------------- scooter ----------------
    this.scooter = makeScooter(); R.add(this.scooter.grp);

    // ---------------- flying food ----------------
    const C = (x: number, y: number, z: number): V3 => [STAND[0] + x, y, STAND[2] + z];
    const add = (obj: THREE.Object3D, p0: V3, v: V3, w: V3, radius: number, r0: V3 = [0, 0, 0]) => { this.fly.push({ obj, p0, r0, v, w, radius }); R.add(obj); return this.fly[this.fly.length - 1]; };
    // somsas burst out of the counter toward the camera and up
    for (let i = 0; i < 9; i++) {
      const s = makeSomsa(); s.scale.setScalar(1.25);
      add(s, C(-0.6 + i * 0.12, COUNTER_Y + 0.1, 0.1), [-1.6 + r() * 3.0, 3.0 + r() * 1.8, 1.0 + r() * 1.6], [(r() - 0.5) * 14, (r() - 0.5) * 10, (r() - 0.5) * 14], 0.04);
    }
    for (let i = 0; i < 2; i++) { const n = makeNon(); add(n, C(0.4 + i * 0.3, COUNTER_Y + 0.07, 0.15), [-0.6 + i * 1.6, 3.6 + i * 0.5, 0.8], [6 + i, 2, 4 - i * 8], 0.02, [0.2, 0, 0]); }
    for (let i = 0; i < 3; i++) { const p = makePiyola(); add(p, C(0.7 + i * 0.12, COUNTER_Y + 0.05, 0.25), [0.4 + r() * 1.2, 2.6 + r() * 1.4, 1.2 + r()], [r() * 12, r() * 8, r() * 12], 0.03); }
    const tp = makeTeapot(); add(tp, C(0.95, COUNTER_Y + 0.12, 0.1), [1.2, 3.2, 0.9], [2, 6, -5], 0.07);
    // the kazan lid: aimed to land on Bek's head at LID_T (solved ballistic)
    const lid = makeLid();
    const lp0 = C(-1.45, 0.85, 0.25), dt = LID_T - TC, tgt: V3 = [0.0, HEAD_TOP + 0.005, 0.03];
    const lv: V3 = [(tgt[0] - lp0[0]) / dt, (tgt[1] - lp0[1] - 0.5 * G * dt * dt) / dt, (tgt[2] - lp0[2]) / dt];
    const lf = add(lid, lp0, lv, [0, 9.42 / dt, 6.28 / dt], 0.02); lf.onHead = tgt; lf.tHead = dt;
    // two somsas follow it onto his head
    for (let i = 0; i < 2; i++) {
      const s = makeSomsa(); s.scale.setScalar(1.25);
      const sp0 = C(-0.3 - i * 0.2, COUNTER_Y + 0.1, 0.1), sdt = dt + 0.12 + i * 0.1, st: V3 = [-0.05 + i * 0.11, HEAD_TOP + 0.045 + i * 0.01, 0.06];
      const sv: V3 = [(st[0] - sp0[0]) / sdt, (st[1] - sp0[1] - 0.5 * G * sdt * sdt) / sdt, (st[2] - sp0[2]) / sdt];
      const ff = add(s, sp0, sv, [8, 3, -6], 0.04); ff.onHead = st; ff.tHead = sdt;
    }

    // crumbs + sesame (instanced) and dust puffs
    const NC = 160;
    this.crumbSeed = new Float32Array(NC * 6);
    for (let i = 0; i < NC; i++) this.crumbSeed.set([STAND[0] - 0.9 + r() * 1.8, COUNTER_Y + 0.1, STAND[2] + 0.1 + r() * 0.3, (r() - 0.5) * 4, 1.5 + r() * 3.5, 0.4 + r() * 2.2], i * 6);
    this.crumbs = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(0.012, 0), std({ color: 0xe7b062, roughness: 0.6 }), NC);
    this.crumbs.castShadow = true; R.add(this.crumbs);
    this.dust = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(0.2, 1), std({ color: 0xd8c4a0, roughness: 1, transparent: true, opacity: 0.55, depthWrite: false }), 14);
    R.add(this.dust);

    // ---------------- Bek ----------------
    const t0 = bekTex("shock", "up", 0, false);
    this.bekMat = new THREE.MeshBasicMaterial({ map: t0, transparent: true, alphaTest: 0.5, side: THREE.DoubleSide, color: new THREE.Color(0.97, 0.96, 0.95) });
    this.bekDepth = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: t0, alphaTest: 0.5 });
    const geo = new THREE.PlaneGeometry(BW * UNIT, BH * UNIT);
    geo.translate(0, (BH / 2 - (BH - FEET)) * UNIT, 0);
    this.bek = new THREE.Mesh(geo, this.bekMat);
    this.bek.castShadow = true; this.bek.customDepthMaterial = this.bekDepth;
    R.add(this.bek);
  }

  private m4 = new THREE.Matrix4();
  private q = new THREE.Quaternion();
  private e = new THREE.Euler();

  /** ballistic position of a flying thing at story time tau (lands and stops on the ground, or on Bek's head) */
  private flyAt(fl: Fly, tau: number, bekY: number) {
    const dt = tau - TC;
    if (dt <= 0) { fl.obj.position.set(...fl.p0); fl.obj.rotation.set(...fl.r0); return; }
    const tg = fl.onHead ? fl.tHead! : (fl.v[1] + Math.sqrt(fl.v[1] ** 2 + 2 * -G * (fl.p0[1] - fl.radius))) / -G;
    const t = Math.min(dt, tg);
    fl.obj.position.set(fl.p0[0] + fl.v[0] * t, fl.p0[1] + fl.v[1] * t + 0.5 * G * t * t, fl.p0[2] + fl.v[2] * t);
    fl.obj.rotation.set(fl.r0[0] + fl.w[0] * t, fl.r0[1] + fl.w[1] * t, fl.r0[2] + fl.w[2] * t);
    if (dt > tg) {
      if (fl.onHead) {
        fl.obj.position.set(fl.onHead[0], fl.onHead[1] + bekY, fl.onHead[2]);
        // settles flat with a small wobble decaying over 0.5 s
        const k = Math.max(0, 1 - (dt - tg) / 0.5);
        fl.obj.rotation.set(0.12 * k * Math.sin((dt - tg) * 30) + 0.06, fl.r0[1] + fl.w[1] * tg, 0.1 * k * Math.cos((dt - tg) * 26) - 0.05);
      } else {
        // landed: slide a little, keep its last spin frozen, lie flat-ish
        const s = Math.min(dt - tg, 0.25);
        fl.obj.position.x += fl.v[0] * 0.25 * s; fl.obj.position.z += fl.v[2] * 0.25 * s;
        fl.obj.position.y = fl.radius;
        fl.obj.rotation.x = Math.round(fl.obj.rotation.x / Math.PI) * Math.PI; fl.obj.rotation.z = Math.round(fl.obj.rotation.z / Math.PI) * Math.PI;
      }
    }
  }

  update(f: number, cam: THREE.PerspectiveCamera) {
    const tau = tauAt(f), t = f / FPS, hov = hoverAt(f);
    const c = camAt(f);
    cam.position.set(...c.pos); cam.up.set(0, 1, 0); cam.lookAt(...c.look); cam.rotateZ((c.roll * Math.PI) / 180);
    cam.fov = c.fov; cam.updateProjectionMatrix(); cam.updateMatrixWorld();

    // Bek (outside time): pose texture, billboard yaw toward the camera, squash-bounce
    const act = actAt(f);
    const tex = bekTex(act.expr, act.arms, act.look, blinkAt(f), act.arms === "wave" ? t * 14 : 0);
    this.bekMat.map = tex; this.bekDepth.map = tex;
    const yaw = Math.atan2(cam.position.x - 0, cam.position.z - 0);
    this.bek.rotation.set(0, yaw, 0.012 * Math.sin(t * 2.1));
    const sq = act.bounce;
    this.bek.scale.set(1 + sq * 0.5, 1 - sq, 1);
    const bekY = 0;

    // scooter: rolls toward the counter, hits at TC, tips over onto its side and slides
    const sg = this.scooter.grp;
    if (tau < TC) {
      sg.position.set(SCOOTER_HIT_X - 0.7 - SCOOTER_V * (TC - tau), 0, SCOOTER_Z);
      sg.rotation.set(0, 0, 0);
      for (const w of this.scooter.wheels) w.rotation.z = -(tau * SCOOTER_V) / 0.23;
    } else {
      const d = tau - TC, tip = smooth(d / 0.45);
      sg.position.set(SCOOTER_HIT_X - 0.7 - 0.35 * (1 - Math.exp(-d * 5)), 0.18 * Math.sin(Math.min(d / 0.35, 1) * Math.PI), SCOOTER_Z + 0.25 * tip);
      sg.rotation.set(-1.35 * tip, 0.4 * tip, 0.22 * Math.sin(Math.min(d / 0.3, 1) * Math.PI));
    }
    // counter shudder at the hit
    const hit = tau - TC;
    this.counter.rotation.z = hit > 0 && hit < 0.4 ? 0.04 * Math.sin(hit * 60) * (1 - hit / 0.4) : 0;

    // flying food
    for (const fl of this.fly) this.flyAt(fl, tau, bekY);
    // while frozen, everything in the air hovers by a hair so the freeze reads as alive
    if (hov) for (const [i, fl] of this.fly.entries()) { if (fl.obj.position.y > 0.2 && !(fl.onHead && tau - TC > fl.tHead!)) { fl.obj.position.y += 0.006 * Math.sin(t * 2.4 + i); fl.obj.rotation.y += 0.04 * Math.sin(t * 1.3 + i); } }

    // crumbs
    const cs = this.crumbSeed, NC = cs.length / 6, dt = tau - TC;
    for (let i = 0; i < NC; i++) {
      let px = cs[i * 6], py = cs[i * 6 + 1], pz = cs[i * 6 + 2];
      if (dt > 0) {
        const vx = cs[i * 6 + 3], vy = cs[i * 6 + 4], vz = cs[i * 6 + 5];
        const tg = (vy + Math.sqrt(vy * vy + 2 * 9.8 * py)) / 9.8, tt = Math.min(dt, tg);
        px += vx * tt; py = Math.max(0.01, py + vy * tt - 4.9 * tt * tt); pz += vz * tt;
        if (hov && py > 0.1) py += 0.004 * Math.sin(t * 3 + i);
      } else { this.m4.makeScale(0, 0, 0); this.crumbs.setMatrixAt(i, this.m4); continue; }
      this.e.set(i, i * 2, 0); this.q.setFromEuler(this.e);
      this.m4.compose(V(px, py, pz), this.q, V(1, 1, 1)); this.crumbs.setMatrixAt(i, this.m4);
    }
    this.crumbs.instanceMatrix.needsUpdate = true;
    // dust puffs at the scooter impact: expand and fade (frozen mid-puff while time stops)
    for (let i = 0; i < 14; i++) {
      const k = dt <= 0 ? 0 : clamp01(dt / 1.2), a = i * 0.45;
      const s = dt <= 0 ? 0 : 0.4 + 2.2 * k;
      this.m4.compose(V(SCOOTER_HIT_X - 0.4 + Math.cos(a) * 0.9 * k, 0.15 + 0.35 * k * (i % 3) / 2, SCOOTER_Z + Math.sin(a) * 0.5 * k), this.q.identity(), V(s, s * 0.7, s));
      this.dust.setMatrixAt(i, this.m4);
    }
    (this.dust.material as THREE.MeshStandardMaterial).opacity = dt <= 0 ? 0 : 0.5 * (1 - clamp01((dt - 0.6) / 1.5));
    this.dust.instanceMatrix.needsUpdate = true;
  }
}

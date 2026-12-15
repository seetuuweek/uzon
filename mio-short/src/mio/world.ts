// The 3D world: a rainy Tokyo back street at night. Real PBR materials, a mirror under the semi-transparent wet
// asphalt (puddles reflect the neon, the store and Mio), fog for depth, additive light cones, rain streaks + splashes.
// Mio and her hand are flat Canvas2D cards (girl.ts) that the scene lights never shade.
import * as THREE from "three";
import { Reflector } from "three/examples/jsm/objects/Reflector.js";
import { asphalt, wetMap, facade, signTex, storeWindow, fasciaTex, pageTex, dotTex, splashTex, rng } from "./paint";
import { mioTex, handTex, W as MW, H as MH, FEET, UNIT, HAND_W, HAND_H } from "./girl";
import { PAGE, MIO, FPS, camAt, mioYaw, handRise, mouthAt, blinkAt, shotOf } from "./story";

const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
const STREET_HALF = 4.5;

const std = (p: THREE.MeshStandardMaterialParameters) => new THREE.MeshStandardMaterial(p);
const glow = (hex: string, k: number) => new THREE.MeshBasicMaterial({ color: new THREE.Color(hex).multiplyScalar(k), toneMapped: true });

export class World {
  root = new THREE.Group();
  private mio: THREE.Mesh;
  private mioMat: THREE.MeshBasicMaterial;
  private hand: THREE.Mesh;
  private page: THREE.Mesh;
  private flaps: THREE.Mesh[] = [];
  private rain: THREE.LineSegments;
  private rainSeed: Float32Array;
  private splashes: THREE.InstancedMesh;
  private bodyDrops: THREE.InstancedMesh;
  private reflector: Reflector;
  private edge!: THREE.Mesh;

  constructor() {
    const R = this.root;
    const r = rng(42);

    // ---------------- sky + fog ----------------
    const sky = new THREE.Mesh(new THREE.SphereGeometry(400, 32, 16), new THREE.ShaderMaterial({
      side: THREE.BackSide, depthWrite: false, fog: false,
      uniforms: {},
      vertexShader: `varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
      fragmentShader: `varying vec3 vP; void main(){
        float h = clamp(vP.y, -0.1, 1.0);
        vec3 top = vec3(0.020, 0.022, 0.055), mid = vec3(0.075, 0.060, 0.140), hor = vec3(0.32, 0.17, 0.20);
        vec3 c = mix(hor, mid, smoothstep(0.0, 0.18, h)); c = mix(c, top, smoothstep(0.18, 0.7, h));
        gl_FragColor = vec4(c, 1.0); }`,
    }));
    R.add(sky);

    // ---------------- lights ----------------
    R.add(new THREE.HemisphereLight(0x39406e, 0x0a0a12, 0.55));
    const moon = new THREE.DirectionalLight(0x8aa0ff, 0.35); moon.position.set(-20, 40, 10); R.add(moon);
    const storeL = new THREE.PointLight(0xe6f6ff, 30, 20, 1.6); storeL.position.set(3.6, 2.4, -8.6); R.add(storeL);
    const pinkL = new THREE.PointLight(0xff3d7f, 14, 14, 1.8); pinkL.position.set(-3.8, 3.6, -6); R.add(pinkL);
    const cyanL = new THREE.PointLight(0x36e0ff, 10, 14, 1.8); cyanL.position.set(-4.0, 4.5, 3.5); R.add(cyanL);
    const lampL = new THREE.PointLight(0xffc27a, 16, 16, 1.7); lampL.position.set(-2.2, 5.2, -3.5); R.add(lampL);
    const vendL = new THREE.PointLight(0xcfe8ff, 6, 6, 2); vendL.position.set(-3.6, 1.3, -1.0); R.add(vendL);

    // ---------------- ground: mirror below, wet asphalt on top ----------------
    this.reflector = new Reflector(new THREE.PlaneGeometry(40, 90), { textureWidth: 540, textureHeight: 960, color: 0x8a8a96, clipBias: 0.002 });
    this.reflector.rotation.x = -Math.PI / 2;
    this.reflector.position.set(0, -0.002, -20);
    R.add(this.reflector);
    const asp = asphalt(), wet = wetMap();
    asp.repeat.set(1, 1); wet.repeat.set(1, 1);
    const groundMat = std({ map: asp, roughness: 0.35, metalness: 0.0, transparent: true, opacity: 1, alphaMap: wet, depthWrite: true });
    // alphaMap: grey = mostly asphalt, white puddles = see the mirror. Invert: we want puddles transparent.
    groundMat.onBeforeCompile = (s) => {
      s.fragmentShader = s.fragmentShader.replace("#include <alphamap_fragment>", `
        float wetK = texture2D( alphaMap, vAlphaMapUv ).g;
        diffuseColor.a *= 1.0 - 0.80 * smoothstep(0.45, 0.95, wetK) - 0.30;`);
    };
    const ground = new THREE.Mesh(new THREE.PlaneGeometry(9, 64), groundMat);
    ground.rotation.x = -Math.PI / 2; ground.position.set(0, 0, -24); R.add(ground);
    // sidewalks + curbs
    const curbMat = std({ color: 0x55565e, roughness: 0.5 });
    for (const s of [-1, 1]) {
      const curb = new THREE.Mesh(new THREE.BoxGeometry(0.25, 0.14, 64), curbMat); curb.position.set(s * (STREET_HALF - 0.12), 0.07, -24); R.add(curb);
      const walk = new THREE.Mesh(new THREE.BoxGeometry(1.2, 0.12, 64), std({ color: 0x2e2f37, roughness: 0.3, metalness: 0.1 })); walk.position.set(s * (STREET_HALF + 0.6), 0.06, -24); R.add(walk);
    }

    // ---------------- buildings ----------------
    const walls = ["#4b4a52", "#5b5250", "#3e4452", "#6a6256", "#47423f", "#58606a"];
    for (const s of [-1, 1]) {
      let z = 9;
      let i = 0;
      while (z > -60) {
        const d = 5 + r() * 5, h = 9 + r() * 14, depth = 9;
        const zc = z - d / 2;
        const isStore = s === 1 && zc < -4.5 && zc > -13;
        const floors = Math.max(3, Math.round(h / 3.1));
        const [alb, emi] = facade(`${s}_${i}`, d, h, walls[(i + (s > 0 ? 3 : 0)) % walls.length], floors);
        const mat = std({ map: alb, emissiveMap: emi, emissive: 0xffffff, emissiveIntensity: 1.4, roughness: 0.8 });
        const side = std({ color: walls[i % walls.length], roughness: 0.85 });
        // the facade faces the street (+x for the left row, -x for the right row): BoxGeometry face order px,nx,py,ny,pz,nz
        const mats = s < 0 ? [mat, side, side, side, side, side] : [side, mat, side, side, side, side];
        const b = new THREE.Mesh(new THREE.BoxGeometry(depth, h, d), mats);
        b.position.set(s * (STREET_HALF + 1.2 + depth / 2), h / 2, zc);
        R.add(b);
        // roof parapet + water tank / AC boxes as dark silhouettes
        const ac = new THREE.Mesh(new THREE.BoxGeometry(1.4, 0.9, 1.1), std({ color: 0x23242b, roughness: 0.7 }));
        ac.position.set(b.position.x - s * 2.5, h + 0.45, zc + (r() - 0.5) * 2); R.add(ac);
        // vertical sign hanging off the facade
        if (r() < 0.75 && !isStore) {
          const sh = 2.2 + r() * 2.5;
          const sm = new THREE.MeshStandardMaterial({ map: signTex(i * 7 + (s > 0 ? 3 : 0)), emissiveMap: signTex(i * 7 + (s > 0 ? 3 : 0)), emissive: 0xffffff, emissiveIntensity: 2.6, roughness: 0.4 });
          const sign = new THREE.Mesh(new THREE.BoxGeometry(0.16, sh, 0.62), [sm, sm, std({ color: 0x111 }), std({ color: 0x111 }), sm, sm]);
          sign.position.set(s * (STREET_HALF + 1.0), 3.2 + r() * 3 + sh / 2, zc + (r() - 0.5) * (d - 1));
          R.add(sign);
        }
        // awning over the ground floor
        if (!isStore && r() < 0.6) {
          const aw = new THREE.Mesh(new THREE.BoxGeometry(1.0, 0.08, d * 0.8), std({ color: ["#7a1f2b", "#1f4d7a", "#2f5e3a"][i % 3], roughness: 0.6 }));
          aw.position.set(s * (STREET_HALF + 0.75), 2.7, zc); aw.rotation.z = s * 0.18; R.add(aw);
        }
        z -= d + 0.15; i++;
      }
    }

    // ---------------- the convenience store (right side, ground floor) ----------------
    const sx = STREET_HALF + 1.19;
    const win = new THREE.Mesh(new THREE.PlaneGeometry(7.2, 2.5), new THREE.MeshBasicMaterial({ map: storeWindow(), color: new THREE.Color(1.7, 1.8, 1.9) }));
    win.position.set(sx, 1.4, -8.6); win.rotation.y = -Math.PI / 2; R.add(win);
    const fascia = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.75, 7.6), new THREE.MeshBasicMaterial({ map: fasciaTex(), color: new THREE.Color(1.8, 1.8, 1.8) }));
    fascia.position.set(sx - 0.1, 3.05, -8.6); R.add(fascia);
    for (const zz of [-12.3, -8.6, -4.9]) { const m = new THREE.Mesh(new THREE.BoxGeometry(0.2, 2.6, 0.12), std({ color: 0x9aa3ad, metalness: 0.7, roughness: 0.3 })); m.position.set(sx - 0.05, 1.3, zz); R.add(m); }
    // light spilling out of the store onto the sidewalk and the wet street
    const spill = new THREE.Mesh(new THREE.PlaneGeometry(3.2, 7.4), new THREE.MeshBasicMaterial({ map: dotTex(), color: new THREE.Color(0.35, 0.42, 0.46), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false }));
    spill.rotation.x = -Math.PI / 2; spill.position.set(sx - 1.6, 0.02, -8.6); R.add(spill);

    // ---------------- vending machines (left) ----------------
    for (const [zz, col] of [[-0.6, "#e8f2ff"], [-1.5, "#ffe9c9"]] as const) {
      const vm = new THREE.Mesh(new THREE.BoxGeometry(0.75, 1.8, 0.8), [std({ color: 0xd8dde4, roughness: 0.4 }), std({ color: 0xd8dde4 }), std({ color: 0xd8dde4 }), std({ color: 0xd8dde4 }), std({ color: 0xd8dde4 }), std({ color: 0xd8dde4 })]);
      vm.position.set(-(STREET_HALF + 0.55), 0.9 + 0.12, zz); R.add(vm);
      const face = new THREE.Mesh(new THREE.PlaneGeometry(0.66, 1.1), glow(col, 2.2)); face.position.set(-(STREET_HALF + 0.17), 1.3, zz); face.rotation.y = Math.PI / 2; R.add(face);
      for (let row = 0; row < 3; row++) for (let c = 0; c < 4; c++) { const can = new THREE.Mesh(new THREE.PlaneGeometry(0.1, 0.18), glow(["#ff4d4d", "#3dbbff", "#ffd23a", "#5ae07a"][(row + c) % 4], 1.4)); can.position.set(-(STREET_HALF + 0.16), 1.6 - row * 0.3, zz - 0.22 + c * 0.15); can.rotation.y = Math.PI / 2; R.add(can); }
    }

    // ---------------- utility poles + sagging wires (the Tokyo look) ----------------
    const poleMat = std({ color: 0x6d6a66, roughness: 0.8 });
    const poles: THREE.Vector3[][] = [[], []];
    for (const [k, s] of [[0, -1], [1, 1]] as const) {
      for (let z = 6; z > -60; z -= 13) {
        const p = new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.17, 10, 10), poleMat); p.position.set(s * (STREET_HALF - 0.1), 5, z + (k ? 5 : 0)); R.add(p);
        const bar = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.1, 0.1), poleMat); bar.position.set(s * (STREET_HALF - 0.1), 8.8, z + (k ? 5 : 0)); R.add(bar);
        const tr = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.3, 0.8, 10), std({ color: 0x8d8f93, roughness: 0.6 })); tr.position.set(s * (STREET_HALF - 0.45), 7.5, z + (k ? 5 : 0)); R.add(tr);
        poles[k].push(V(s * (STREET_HALF - 0.1), 8.8, z + (k ? 5 : 0)));
      }
    }
    const wireMat = new THREE.MeshBasicMaterial({ color: 0x050507 });
    const wire = (a: THREE.Vector3, b: THREE.Vector3, sag: number, off: number) => {
      const pts: THREE.Vector3[] = [];
      for (let i = 0; i <= 16; i++) { const t = i / 16; const p = a.clone().lerp(b, t); p.y -= sag * 4 * t * (1 - t); p.x += off; pts.push(p); }
      R.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 24, 0.018, 4), wireMat));
    };
    for (const row of poles) for (let i = 0; i + 1 < row.length; i++) for (const off of [-0.6, 0, 0.6]) wire(row[i], row[i + 1], 0.5 + Math.abs(off) * 0.4, off);
    for (let i = 0; i < Math.min(poles[0].length, poles[1].length); i += 2) wire(poles[0][i], poles[1][i], 0.8, 0); // across the street

    // ---------------- street lamp + volumetric cone ----------------
    const lamp = new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.12, 0.3), glow("#ffd9a0", 3)); lamp.position.set(-2.2, 5.4, -3.5); R.add(lamp);
    const arm = new THREE.Mesh(new THREE.BoxGeometry(2.4, 0.08, 0.08), poleMat); arm.position.set(-3.3, 5.5, -3.5); R.add(arm);
    const coneMat = new THREE.ShaderMaterial({
      transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
      uniforms: { col: { value: new THREE.Color(0.55, 0.38, 0.20) } },
      vertexShader: `varying float vH; varying vec3 vN; varying vec3 vV; void main(){ vH = uv.y; vec4 mv = modelViewMatrix*vec4(position,1.0); vN = normalize(normalMatrix*normal); vV = normalize(-mv.xyz); gl_Position = projectionMatrix*mv; }`,
      fragmentShader: `uniform vec3 col; varying float vH; varying vec3 vN; varying vec3 vV; void main(){ float rim = pow(abs(dot(vN, vV)), 1.6); gl_FragColor = vec4(col * vH * vH * rim * 0.55, 1.0); }`,
    });
    const cone = new THREE.Mesh(new THREE.ConeGeometry(2.4, 5.3, 32, 1, true), coneMat); cone.position.set(-2.2, 2.7, -3.5); R.add(cone);
    // the store light also hazes the rain in front of it
    const haze = new THREE.Mesh(new THREE.PlaneGeometry(3.5, 3.2), new THREE.MeshBasicMaterial({ map: dotTex(), color: new THREE.Color(0.22, 0.27, 0.30), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }));
    haze.position.set(sx - 0.8, 1.6, -8.6); haze.rotation.y = -Math.PI / 2; R.add(haze);

    // ---------------- the torn manga page + flaps ----------------
    this.page = new THREE.Mesh(new THREE.PlaneGeometry(0.42, 0.59), new THREE.MeshStandardMaterial({ map: pageTex(), transparent: true, alphaTest: 0.5, roughness: 0.25, emissive: 0x222226, emissiveMap: pageTex() }));
    this.page.rotation.x = -Math.PI / 2; this.page.rotation.z = 0.35; this.page.position.set(...PAGE); R.add(this.page);
    for (let k = 0; k < 3; k++) {
      const fl = new THREE.Mesh(new THREE.PlaneGeometry(0.05, 0.04), new THREE.MeshBasicMaterial({ color: 0x9a978f, side: THREE.DoubleSide }));
      this.flaps.push(fl); R.add(fl);
    }
    this.hand = new THREE.Mesh(new THREE.PlaneGeometry(HAND_W * 0.00052, HAND_H * 0.00052), new THREE.MeshBasicMaterial({ map: handTex(), transparent: true, alphaTest: 0.5, side: THREE.DoubleSide }));
    R.add(this.hand);

    // ---------------- Mio (flat card) ----------------
    this.mioMat = new THREE.MeshBasicMaterial({ map: mioTex(0, false), transparent: true, alphaTest: 0.5, side: THREE.DoubleSide, color: new THREE.Color(0.93, 0.92, 0.98) });
    const geo = new THREE.PlaneGeometry(MW * UNIT, MH * UNIT);
    geo.translate(0, (MH / 2 - (MH - FEET)) * UNIT, 0);
    this.mio = new THREE.Mesh(geo, this.mioMat);
    this.mio.position.set(...MIO);
    R.add(this.mio);
    // paper edge so the 90-degree turn reads as a thin black line, not as nothing
    const edge = new THREE.Mesh(new THREE.BoxGeometry(0.006, 1.5, 0.006), new THREE.MeshBasicMaterial({ color: 0x101014 }));
    edge.position.set(0, 0.8, 0); this.mio.add(edge); this.edge = edge;

    // ---------------- rain ----------------
    const N = 5200;
    const pos = new Float32Array(N * 6);
    this.rainSeed = new Float32Array(N * 3);
    for (let i = 0; i < N; i++) { this.rainSeed[i * 3] = -7 + r() * 16; this.rainSeed[i * 3 + 1] = r(); this.rainSeed[i * 3 + 2] = -16 + r() * 20; }
    const rg = new THREE.BufferGeometry(); rg.setAttribute("position", new THREE.BufferAttribute(pos, 3));
    this.rain = new THREE.LineSegments(rg, new THREE.LineBasicMaterial({ color: 0xb8c6e0, transparent: true, opacity: 0.42, depthWrite: false, blending: THREE.AdditiveBlending }));
    this.rain.frustumCulled = false; R.add(this.rain);
    const spGeo = new THREE.PlaneGeometry(0.16, 0.08);
    this.splashes = new THREE.InstancedMesh(spGeo, new THREE.MeshBasicMaterial({ map: splashTex(), transparent: true, depthWrite: false, color: new THREE.Color(0.45, 0.5, 0.58), blending: THREE.AdditiveBlending }), 500);
    this.splashes.frustumCulled = false; R.add(this.splashes);
    this.bodyDrops = new THREE.InstancedMesh(new THREE.PlaneGeometry(0.05, 0.025), new THREE.MeshBasicMaterial({ map: splashTex(), transparent: true, depthWrite: false, color: new THREE.Color(0.95, 0.97, 1.0) }), 60);
    this.bodyDrops.frustumCulled = false; R.add(this.bodyDrops);
  }

  private m4 = new THREE.Matrix4();
  private q = new THREE.Quaternion();

  /** pose everything for frame f; camera is set here too */
  update(f: number, cam: THREE.PerspectiveCamera) {
    const t = f / FPS;
    const c = camAt(f);
    cam.position.set(...c.pos);
    cam.up.set(0, 1, 0);
    cam.lookAt(...c.look);
    cam.rotateZ((c.roll * Math.PI) / 180);
    cam.fov = c.fov; cam.updateProjectionMatrix();
    cam.updateMatrixWorld();
    const shot = shotOf(f);

    // Mio: only in shots 2-4 (in shot 1 she is still "inside" the page)
    this.mio.visible = shot >= 2;
    this.mioMat.map = mioTex(mouthAt(f), blinkAt(f));
    this.mio.rotation.y = mioYaw(f);
    this.edge.visible = Math.abs(this.mio.rotation.y) > 1.25;
    // a tiny scared breathing sway, planted feet
    this.mio.rotation.z = 0.006 * Math.sin(t * 5.1);
    this.mio.scale.y = 1 + 0.004 * Math.sin(t * 6.3);

    // hand out of the page (shot 1 only); it rises from below the asphalt, so the page edge "cuts" it
    this.hand.visible = shot === 1;
    const hr = handRise(f);
    this.hand.position.set(PAGE[0] + 0.02, hr + (HAND_H * 0.00052) / 2, PAGE[2] + 0.02);
    this.hand.lookAt(cam.position.x, this.hand.position.y, cam.position.z);
    this.hand.rotation.z = 0.08 * Math.sin(t * 9);
    this.flaps.forEach((fl, k) => {
      const u = Math.max(0, Math.min(1, (f - 10 - k * 2) / 8));
      fl.visible = shot === 1;
      fl.position.set(PAGE[0] + 0.02 + (k - 1) * 0.07, 0.014 + u * 0.03, PAGE[2] + 0.03 + (k % 2) * 0.03);
      fl.rotation.set(-Math.PI / 2 + u * (1.1 + k * 0.3), 0, (k - 1) * 0.6);
    });

    // rain: streaks fall 9 m/s, stretched along the fall, deterministic per frame
    const pos = this.rain.geometry.attributes.position.array as Float32Array;
    const N = this.rainSeed.length / 3, HGT = 7.5, LEN = 0.22, vel = 9;
    for (let i = 0; i < N; i++) {
      const x = this.rainSeed[i * 3], z = this.rainSeed[i * 3 + 2];
      const y = (((this.rainSeed[i * 3 + 1] * HGT - vel * t) % HGT) + HGT) % HGT;
      pos.set([x + 0.02, y + LEN, z, x, y, z], i * 6);
    }
    this.rain.geometry.attributes.position.needsUpdate = true;

    // splashes on the asphalt: each lives 3 frames, positions hashed by frame
    const sr = rng(1000 + f);
    let n = 0;
    const camRight = new THREE.Vector3().setFromMatrixColumn(cam.matrixWorld, 0);
    for (; n < 500; n++) {
      const x = -4 + sr() * 9.5, z = -12 + sr() * 15, s = 0.5 + sr() * 1.1;
      const near = shot === 1 ? (sr() < 0.5) : false;
      const px = near ? PAGE[0] + (sr() - 0.5) * 0.8 : x, pz = near ? PAGE[2] + (sr() - 0.5) * 0.8 : z;
      this.q.setFromUnitVectors(V(1, 0, 0), V(camRight.x, 0, camRight.z).normalize());
      this.m4.compose(V(px, 0.03 * s, pz), this.q, V(s * (near ? 0.14 : 1), s * (near ? 0.14 : 1), s));
      this.splashes.setMatrixAt(n, this.m4);
    }
    this.splashes.instanceMatrix.needsUpdate = true;

    // raindrops bouncing off her flat body: little crowns on her head and shoulders, facing the camera
    const br = rng(5000 + f);
    const yaw = this.mio.rotation.y;
    const bodyPts: [number, number][] = [[-0.12, 1.55], [0.1, 1.56], [0.0, 1.6], [-0.2, 1.05], [0.22, 1.06], [-0.27, 0.85], [0.28, 0.8], [0.0, 1.0], [-0.1, 0.72], [0.15, 0.7]];
    let m = 0;
    if (shot >= 2) {
      for (let i = 0; i < 60; i++) {
        if (br() < 0.82) continue;
        const [bx, by] = bodyPts[Math.floor(br() * bodyPts.length)];
        const jx = bx + (br() - 0.5) * 0.08, jy = by + (br() - 0.5) * 0.05;
        const s = 0.6 + br() * 0.8;
        this.q.setFromEuler(new THREE.Euler(0, yaw, 0));
        const p = V(jx * Math.cos(yaw), jy, -jx * Math.sin(yaw) + 0.02);
        this.m4.compose(p, this.q, V(s, s, s));
        this.bodyDrops.setMatrixAt(m++, this.m4);
      }
    }
    for (; m < 60; m++) { this.m4.makeScale(0, 0, 0); this.bodyDrops.setMatrixAt(m, this.m4); }
    this.bodyDrops.instanceMatrix.needsUpdate = true;

    // focus target for the lens
    return this.root;
  }
}

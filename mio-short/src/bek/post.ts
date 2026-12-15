// Display-referred finishing pass: VHS-style rewind look (chroma split, scanlines, wobble) + gentle grade + vignette.
import { Effect, BlendFunction } from "postprocessing";
import { Uniform } from "three";

const frag = /* glsl */ `
uniform float rewind;  // 0..1
uniform float seed;
uniform float vig;
float h(float x) { return fract(sin(x * 91.7) * 43758.5453); }
void mainImage(const in vec4 inputColor, const in vec2 uv, out vec4 outputColor) {
  vec3 c = inputColor.rgb;
  if (rewind > 0.001) {
    float band = step(0.985, h(floor(uv.y * 90.0) + seed * 7.0));
    float wob = (sin(uv.y * 40.0 + seed * 3.0) * 0.0015 + band * 0.012) * rewind;
    vec2 o = vec2(0.004 * rewind, 0.0);
    c.r = texture2D(inputBuffer, uv + o + vec2(wob, 0.0)).r;
    c.g = texture2D(inputBuffer, uv + vec2(wob, 0.0)).g;
    c.b = texture2D(inputBuffer, uv - o + vec2(wob, 0.0)).b;
    c *= 1.0 - 0.10 * rewind * step(0.5, fract(uv.y * resolution.y / 4.0));
    c = mix(c, c * vec3(0.92, 0.98, 1.08), rewind);
  }
  float l = dot(c, vec3(0.2126, 0.7152, 0.0722));
  c = mix(vec3(l), c, 1.08);
  vec2 d = uv - 0.5; d.x *= 0.6;
  c *= 1.0 - vig * smoothstep(0.3, 0.8, length(d));
  outputColor = vec4(c, inputColor.a);
}`;
export class FinishEffect extends Effect {
  constructor() {
    super("FinishEffect", frag, { blendFunction: BlendFunction.NORMAL, uniforms: new Map<string, Uniform>([["rewind", new Uniform(0)], ["seed", new Uniform(0)], ["vig", new Uniform(0.22)]]) });
  }
  set rewind(v: number) { (this.uniforms.get("rewind") as Uniform).value = v; }
  set seed(v: number) { (this.uniforms.get("seed") as Uniform).value = v; }
}

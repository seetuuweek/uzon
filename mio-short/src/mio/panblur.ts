// Directional (horizontal) motion blur for the whip-pan + a soft night grade and vignette, display-referred.
import { Effect, BlendFunction } from "postprocessing";
import { Uniform } from "three";

const frag = /* glsl */ `
uniform float amount;   // blur length in screen widths
uniform float vig;
void mainImage(const in vec4 inputColor, const in vec2 uv, out vec4 outputColor) {
  vec3 c = inputColor.rgb;
  if (amount > 0.0005) {
    vec3 acc = vec3(0.0); float wsum = 0.0;
    for (int i = 0; i < 32; i++) {
      float t = (float(i) / 31.0 - 0.5);
      float w = 1.0 - abs(t) * 0.8;
      acc += texture2D(inputBuffer, uv + vec2(t * amount, 0.0)).rgb * w; wsum += w;
    }
    c = acc / wsum;
  }
  // night grade: lift the shadows toward blue-violet, keep highlights neutral, a little more saturation
  float l = dot(c, vec3(0.2126, 0.7152, 0.0722));
  c = mix(vec3(l), c, 1.12);
  c += vec3(0.010, 0.008, 0.028) * (1.0 - smoothstep(0.0, 0.35, l));
  vec2 d = uv - 0.5; d.x *= 0.62;
  c *= 1.0 - vig * smoothstep(0.25, 0.75, length(d));
  outputColor = vec4(c, inputColor.a);
}`;

export class PanBlurEffect extends Effect {
  constructor() {
    super("PanBlurEffect", frag, { blendFunction: BlendFunction.NORMAL, uniforms: new Map<string, Uniform>([["amount", new Uniform(0)], ["vig", new Uniform(0.38)]]) });
  }
  set amount(v: number) { (this.uniforms.get("amount") as Uniform).value = v; }
}

// Renderer + Post (Tiefenunschärfe, Farbe, Vignette, Farbschleier) – deterministisch, Bild für Bild.
import * as THREE from './three.module.min.js';
const VS = 'varying vec2 v; void main(){ v=uv; gl_Position=vec4(position.xy,0.,1.); }';
export class Engine {
  constructor(W, H) {
    this.W = W; this.H = H;
    const r = this.r = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
    r.setPixelRatio(1); r.setSize(W, H, false); r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap; r.outputColorSpace = THREE.LinearSRGBColorSpace;
    this.rt = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 4, depthTexture: new THREE.DepthTexture(W, H, THREE.UnsignedIntType) });
    const q = 3, o = { type: THREE.HalfFloatType, depthBuffer: false }; this.a = new THREE.WebGLRenderTarget(W / q | 0, H / q | 0, o); this.b = new THREE.WebGLRenderTarget(W / q | 0, H / q | 0, o);
    this.cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); this.quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); this.qs = new THREE.Scene(); this.qs.add(this.quad);
    const lin = 'float ld(float d){ return near*far/(far-d*(far-near)); } float coc(float z){ return smoothstep(f0,f1,z); }';
    const U = this.U = { near: { value: .1 }, far: { value: 100 }, f0: { value: 6 }, f1: { value: 14 } };
    this.down = new THREE.ShaderMaterial({ vertexShader: VS, uniforms: { ...U, c: { value: this.rt.texture }, d: { value: this.rt.depthTexture }, px: { value: new THREE.Vector2(1 / W, 1 / H) } }, depthTest: false,
      fragmentShader: `varying vec2 v; uniform sampler2D c,d; uniform vec2 px; uniform float near,far,f0,f1; ${lin} void main(){ vec4 s=vec4(0.); for(int i=-1;i<=1;i+=2) for(int j=-1;j<=1;j+=2){ vec2 u=v+vec2(i,j)*px*.75; float k=coc(ld(texture2D(d,u).r))+1e-4; s+=vec4(min(texture2D(c,u).rgb,vec3(3.))*k,k);} gl_FragColor=s*.25; }` });
    this.blur = new THREE.ShaderMaterial({ vertexShader: VS, uniforms: { c: { value: null }, dir: { value: new THREE.Vector2() } }, depthTest: false,
      fragmentShader: 'varying vec2 v; uniform sampler2D c; uniform vec2 dir; void main(){ vec4 s=texture2D(c,v)*.16; float w[6]; w[0]=.15;w[1]=.12;w[2]=.09;w[3]=.055;w[4]=.03;w[5]=.015; for(int i=0;i<6;i++){ vec2 o=dir*float(i+1); s+=(texture2D(c,v+o)+texture2D(c,v-o))*w[i]; } gl_FragColor=s; }' });
    this.final = new THREE.ShaderMaterial({ vertexShader: VS, uniforms: { ...U, c: { value: this.rt.texture }, d: { value: this.rt.depthTexture }, bl: { value: this.a.texture }, tint: { value: new THREE.Vector3(1, 1, 1) }, vig: { value: .22 }, sat: { value: 1.12 }, exp: { value: 1 }, flash: { value: 0 }, zoom: { value: 0 } }, depthTest: false,
      fragmentShader: `varying vec2 v; uniform sampler2D c,d,bl; uniform vec3 tint; uniform float near,far,f0,f1,vig,sat,exp,flash,zoom; ${lin}
      vec3 tone(vec3 x){ x*=exp; vec3 y=x/(1.+max(x-.72,0.)*.62); return y; }
      void main(){ vec3 s=vec3(0.); if(zoom>.001){ for(int i=0;i<10;i++){ s+=texture2D(c,.5+(v-.5)*(1.-zoom*float(i)/10.)).rgb; } s/=10.; } else s=texture2D(c,v).rgb;
        float k=coc(ld(texture2D(d,v).r)); vec4 b=texture2D(bl,v); vec3 bb=b.rgb/max(b.a,1e-3); s=mix(s,bb,smoothstep(.05,.45,k)*step(1e-3,b.a));
        s=tone(s)*tint; float l=dot(s,vec3(.3,.59,.11)); s=mix(vec3(l),s,sat); vec2 q=(v-.5)*vec2(.9,1.05); s*=1.-vig*smoothstep(.12,.62,dot(q,q)*1.6); s=mix(s,vec3(1.),flash);
        s=clamp(s,0.,1.); s=mix(s*12.92,1.055*pow(s,vec3(1./2.4))-.055,step(.0031308,s)); gl_FragColor=vec4(s,1.); }` });
  }
  pass(m, t) { this.quad.material = m; this.r.setRenderTarget(t); this.r.render(this.qs, this.cam); }
  render(scene, cam, { f0 = 6, f1 = 14, radius = 0.8, tint = [1, 1, 1], vig = .22, sat = 1.04, exp = 1, flash = 0, zoom = 0 } = {}) {
    const { r, U } = this; U.near.value = cam.near; U.far.value = cam.far; U.f0.value = f0; U.f1.value = f1;
    r.setRenderTarget(this.rt); r.render(scene, cam);
    this.pass(this.down, this.a);
    const bx = this.blur.uniforms;
    for (const k of [1, 1.7]) { bx.c.value = this.a.texture; bx.dir.value.set(radius * k / this.a.width, 0); this.pass(this.blur, this.b); bx.c.value = this.b.texture; bx.dir.value.set(0, radius * k / this.a.height); this.pass(this.blur, this.a); }
    const u = this.final.uniforms; u.tint.value.set(...tint); u.vig.value = vig; u.sat.value = sat; u.exp.value = exp; u.flash.value = flash; u.zoom.value = zoom;
    this.pass(this.final, null);
  }
}
export function lights(scene, { key = '#fff3dc', ki = 2.5, dir = [3.5, 7, 7.5], sky = '#d8f3ff', ground = '#ffcf9e', hi = 2.0, rim = '#9ff0ff', ri = 0.9, size = 9, map = 2048 } = {}) {
  const h = new THREE.HemisphereLight(sky, ground, hi); scene.add(h);
  const k = new THREE.DirectionalLight(key, ki); k.position.set(...dir); k.castShadow = true; k.shadow.mapSize.set(map, map); const c = k.shadow.camera; c.left = c.bottom = -size; c.right = c.top = size; c.near = .5; c.far = 50; k.shadow.bias = -0.0006; k.shadow.normalBias = 0.03; k.shadow.radius = 3; scene.add(k, k.target);
  const b = new THREE.DirectionalLight(rim, ri); b.position.set(-5, 5, -7); scene.add(b);
  return { h, k, b };
}

import * as THREE from 'three';

// Converte a captura cúbica linear numa panorâmica Radiance com o norte no topo.
// A passagem por RGBA8 permite ler radiância HDR também em implementações WebGL
// cujo formato de leitura dos alvos de meia precisão depende do dispositivo.
export function panoramaBaker(renderer) {
  const w = 512, h = 256;
  const target = new THREE.WebGLRenderTarget(w, h, { depthBuffer: false });
  const mat = new THREE.ShaderMaterial({
    uniforms: { cube: { value: null } },
    vertexShader: 'varying vec2 xy; void main(){ xy = uv; gl_Position = vec4(position.xy, 0., 1.); }',
    fragmentShader: `uniform samplerCube cube;
      varying vec2 xy;
      void main() {
        float lon = (xy.x - 0.5) * 6.2831853, lat = (0.5 - xy.y) * 3.14159265;
        vec3 dir = vec3(cos(lat)*cos(lon), sin(lat), cos(lat)*sin(lon));
        vec3 rgb = max(textureCube(cube, dir).rgb, vec3(0.0));
        float expn = ceil(log2(max(max(rgb.r, rgb.g), max(rgb.b, 1e-16))));
        gl_FragColor = vec4(rgb / exp2(expn), (expn + 128.) / 255.);
      }`,
    depthWrite: false, depthTest: false, toneMapped: false,
  });
  const scene = new THREE.Scene(), camera = new THREE.Camera();
  const geo = new THREE.PlaneGeometry(2, 2);
  const quad = new THREE.Mesh(geo, mat);
  quad.frustumCulled = false;
  scene.add(quad);
  return {
    read(cube) {
      mat.uniforms.cube.value = cube;
      renderer.setRenderTarget(target);
      renderer.render(scene, camera);
      const data = new Uint8Array(w * h * 4);
      renderer.readRenderTargetPixels(target, 0, 0, w, h, data);
      renderer.setRenderTarget(null);
      let file = '#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n-Y ' + h + ' +X ' + w + '\n';
      for (let i = 0; i < data.length; i += 16384) file += String.fromCharCode(...data.subarray(i, i + 16384));
      return btoa(file);
    },
    dispose() { mat.dispose(); geo.dispose(); target.dispose(); },
  };
}

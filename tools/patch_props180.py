# props v180: surface detail for every prop, furniture piece, loot item, the van and the house.
# The models are untextured (flat material colour x baked vertex colour). propDetail() gives each material a class
# by its name (wood / metal / rust / soft / mineral / paint) and adds, in object space so it sticks to the object:
# grain or brushing in the colour, a matching fine relief in the normal, uneven roughness, grime in the blotches and
# dust settled on upward faces. One small generated texture, three lookups per fragment; off on the lowest graphics.
# Idempotent. Run from dead-air/:  python tools/patch_props180.py && python build.py
import io, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def rd(n): return io.open(os.path.join(ROOT, 'src', n), encoding='utf-8').read()
def wr(n, s): io.open(os.path.join(ROOT, 'src', n), 'w', encoding='utf-8', newline='').write(s)
def rep(s, a, b, tag):
    if b in s: return s
    assert s.count(a) == 1, (tag, s.count(a))
    return s.replace(a, b)

JS = r'''/* ---- props v180: surface detail by material class ---- */
function detailTex(){if(detailTex.t)return detailTex.t;const N=256,c=document.createElement('canvas');c.width=c.height=N;const x=c.getContext('2d'),id=x.createImageData(N,N),d=id.data,R=mulberry(977);
  const lat=(px,py)=>{const a=new Float32Array(px*py);for(let i=0;i<a.length;i++)a[i]=R();return (u,v)=>{u*=px;v*=py;const x0=Math.floor(u),y0=Math.floor(v);let fx=u-x0,fy=v-y0;fx=fx*fx*(3-2*fx);fy=fy*fy*(3-2*fy);const xa=x0%px,xb=(x0+1)%px,ya=(y0%py)*px,yb=((y0+1)%py)*px;return (a[ya+xa]*(1-fx)+a[ya+xb]*fx)*(1-fy)+(a[yb+xa]*(1-fx)+a[yb+xb]*fx)*fy;};};
  const g1=lat(96,96),g2=lat(40,40),s1=lat(5,128),s2=lat(9,64),s3=lat(3,24),b1=lat(3,3),b2=lat(7,7),b3=lat(16,16);
  /* R = fine grain, G = streaks running along u, B = broad blotches; all tile */
  for(let j=0,i=0;j<N;j++)for(let k=0;k<N;k++,i+=4){const u=k/N,v=j/N;d[i]=255*(0.45*g1(u,v)+0.25*g2(u,v)+0.3*R());d[i+1]=255*(0.5*s1(u,v)+0.3*s2(u,v)+0.2*s3(u,v));d[i+2]=255*(0.5*b1(u,v)+0.3*b2(u,v)+0.2*b3(u,v));d[i+3]=255;}
  x.putImageData(id,0,0);const t=new THREE.CanvasTexture(c);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.anisotropy=4;return detailTex.t=t;}
/* [name test, colour amount, roughness amount, relief in metres, repeats per metre, stretch u, stretch v, streak share, blotch share, rust] */
const PROP_DET=[[/rust/,0.30,0.25,0.004,2.2,1,1,0.2,0.5,1],
  [/wood|cork|jute|straw|canvas|paper|folder|linen/,0.34,0.22,0.003,1.3,0.6,4.0,0.85,0.15,0],
  [/metal|chrome|brass|tin|gold|copper|bronze|steel|k_trim|camgrey|kx_cab/,0.16,0.40,0.0015,3.0,0.5,6.0,0.7,0.25,0],
  [/cloth|blanket|cushion|coat|fab_|ticking|pall|leather|rubber|vinyl|dollhair/,0.22,0.15,0.004,14.0,1,1,0.0,0.2,0],
  [/conc|stone|bone|marble|rock|slate|chalk|salt|k_wall|k_floor|k_ceil|epoxy/,0.26,0.25,0.004,2.4,1,1,0.1,0.45,0],
  [/./,0.14,0.28,0.0015,2.6,1,1,0.3,0.4,0]];
const PROP_SKIP=/glass|water|fluid|screen|tube|lamp|emit|led|light|lens|crystal|lava|blood|wet|stain|dirt|dust|leaf|smear|grime|exit|marquee|mirror|cryo|vein|reagent|specimen|amber|sample|mouth/;
function propDetail(mat){if(!mat||!mat.isMeshStandardMaterial||mat.userData.det||S.set.gfx<1)return;mat.userData.det=1;
  if(mat.transparent||PROP_SKIP.test(mat.name)||(mat.emissive&&mat.emissiveIntensity>0&&mat.emissive.getHex()!==0))return;
  const c=PROP_DET.find(r=>r[0].test(mat.name));
  mat.customProgramCacheKey=()=>'propdet';
  mat.onBeforeCompile=sh=>{sh.uniforms.uDetTex={value:detailTex()};sh.uniforms.uDet={value:new THREE.Vector4(c[1],c[2],c[3],c[4])};sh.uniforms.uDet2={value:new THREE.Vector4(c[7],c[8],c[9],0.5)};sh.uniforms.uAni={value:new THREE.Vector2(c[5],c[6])};
    sh.vertexShader='varying vec3 vObjP;varying vec3 vObjN;varying float vUpN;\n'+sh.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n{vObjP=position;vObjN=normal;vec3 wnD=normal;\n#ifdef USE_INSTANCING\nwnD=mat3(instanceMatrix)*wnD;\n#endif\nvUpN=normalize(mat3(modelMatrix)*wnD).y;}');
    sh.fragmentShader=('uniform sampler2D uDetTex;uniform vec4 uDet;uniform vec4 uDet2;uniform vec2 uAni;varying vec3 vObjP;varying vec3 vObjN;varying float vUpN;float dH=0.5;float dDust=0.0;\n'+sh.fragmentShader)
      .replace('#include <color_fragment>','#include <color_fragment>\n{vec3 dW=pow(abs(vObjN),vec3(4.0));dW/=dW.x+dW.y+dW.z+0.0001;vec3 dP=vObjP*uDet.w;vec3 dT=texture2D(uDetTex,dP.zy*uAni).rgb*dW.x+texture2D(uDetTex,dP.xz*uAni).rgb*dW.y+texture2D(uDetTex,dP.xy*uAni).rgb*dW.z;'+
        'dH=mix(mix(dT.r,dT.g,uDet2.x),dT.b,uDet2.y);diffuseColor.rgb*=1.0+(dH-0.5)*uDet.x*2.0;diffuseColor.rgb*=1.0-0.3*uDet2.y*smoothstep(0.5,0.8,dT.b);'+
        'diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*vec3(1.3,0.72,0.45),uDet2.z*smoothstep(0.35,0.7,dT.b)*0.7);'+
        'dDust=smoothstep(0.55,0.92,vUpN)*uDet2.w*(0.45+dT.b);float dL=dot(diffuseColor.rgb,vec3(0.3,0.5,0.2));diffuseColor.rgb=mix(diffuseColor.rgb,vec3(dL*1.1+0.03),dDust*0.55);}')
      .replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nroughnessFactor=clamp(roughnessFactor+(dH-0.5)*uDet.y*2.0+dDust*0.35,0.06,1.0);')
      .replace('#include <normal_fragment_maps>','#include <normal_fragment_maps>\n{vec3 sX=dFdx(-vViewPosition);vec3 sY=dFdy(-vViewPosition);vec3 r1=cross(sY,normal);vec3 r2=cross(normal,sX);float fD=dot(sX,r1)*(float(gl_FrontFacing)*2.0-1.0);vec2 dHd=vec2(dFdx(dH),dFdy(dH))*uDet.z*(1.0-dDust*0.6);normal=normalize(abs(fD)*normal-sign(fD)*(dHd.x*r1+dHd.y*r2));}');};
  mat.needsUpdate=true;}
'''

s = rd('p4.js')
s = rep(s, "/* ---- surfaces v170 ---- */", JS + "/* ---- surfaces v170 ---- */", 'js')
s = rep(s, "o.material.depthWrite=false;}}});self.g[k]=g;",
        "o.material.depthWrite=false;}if(/^(props|kit|loot|home|van)$/.test(k))for(const pm of (Array.isArray(o.material)?o.material:[o.material]))propDetail(pm);}});self.g[k]=g;", 'hook')
s = rep(s, "const m=src.clone(),n=src.name;", "const m=src.clone(),n=src.name;m.userData={};propDetail(m);/* a clone does not carry the detail shader */", 'arch')
# rebuilt everyday props live in the kit as np_<name> (blender/da_scripts/kit_props_d.py): use them in place of the props.glb ones
s = rep(s, "let o=g.scene.getObjectByName(name);", "let o=(lib==='props'&&this.g.kit&&this.g.kit.scene.getObjectByName('np_'+name))||g.scene.getObjectByName(name);", 'np')
s = rep(s, "?v=18", "?v=19", 'key')
wr('p4.js', s)
print('patched')

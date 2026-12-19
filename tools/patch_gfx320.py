# gfx v320: a realistic look instead of the drawn one.
#  - the black outline pass is gone; the same pass now does ambient occlusion from the depth buffer (dark where
#    surfaces meet: under furniture, in corners, behind pipes)
#  - an environment map (one small dark room with two ceiling strips, built once with PMREM) so metal, glass and wet
#    floors reflect something instead of going black
#  - every torch and headlight has a hot centre, a dimmer spill and a faint ring at the edge
#  - a slight lens vignette
# No lights are added or removed. Idempotent. Run from dead-air/:  python tools/patch_gfx320.py && python build.py
import io, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def rd(n): return io.open(os.path.join(ROOT, 'src', n), encoding='utf-8').read()
def wr(n, s): io.open(os.path.join(ROOT, 'src', n), 'w', encoding='utf-8', newline='').write(s)
def rep(s, a, b, tag):
    if b in s: return s
    assert s.count(a) == 1, (tag, s.count(a))
    return s.replace(a, b)

s = rd('p4.js')
# ---- torch beam + environment
s = rep(s, "function initRenderer(){",
    "/* ---- gfx v320 ---- */\n"
    "(function(){const k='lights_pars_begin',a=THREE.ShaderChunk[k],b=a.replace(/float spotEffect\\s*=\\s*smoothstep\\(\\s*spotLight\\.coneCos\\s*,\\s*spotLight\\.penumbraCos\\s*,\\s*angleCos\\s*\\)\\s*;/,"
    "'float spotEffect=smoothstep(spotLight.coneCos,spotLight.penumbraCos,angleCos);{float tQ=clamp((angleCos-spotLight.coneCos)/max(1.0-spotLight.coneCos,0.0001),0.0,1.0);spotEffect*=0.62+0.85*smoothstep(0.55,0.97,tQ)+0.14*smoothstep(0.06,0.16,tQ)*(1.0-smoothstep(0.16,0.3,tQ));}');"
    "if(a===b)console.warn('gfx: spot chunk not found');THREE.ShaderChunk[k]=b;})();\n"
    "function envTex(){if(G.envT!==undefined)return G.envT;G.envT=null;try{const sc=new THREE.Scene(),bx=(w,h,d,x,y,z,r,g,b,back)=>{const m=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),new THREE.MeshBasicMaterial({side:back?THREE.BackSide:THREE.FrontSide}));m.material.color.setRGB(r,g,b);m.position.set(x,y,z);sc.add(m);};\n"
    "  bx(14,5,14,0,0.4,0,0.011,0.012,0.014,true);bx(13.9,0.02,13.9,0,-2.05,0,0.02,0.017,0.014);/* a dark room, a slightly warmer floor */\n"
    "  bx(2.6,0.04,0.34,-1.6,2.85,-2.2,1.5,1.36,1.15);bx(2.6,0.04,0.34,2.4,2.85,3.0,1.5,1.36,1.15);/* two ceiling strips */\n"
    "  bx(0.04,2.2,1.2,-6.9,-0.9,1.5,0.1,0.14,0.2);/* a doorway with something paler beyond it */\n"
    "  const pm=new THREE.PMREMGenerator(G.ren);G.envT=pm.fromScene(sc,0.035,0.1,40).texture;pm.dispose();}catch(e){console.warn('env',e);}return G.envT;}\n"
    "function initRenderer(){", 'env')
s = rep(s, "G.crLights=[];G.scene=new THREE.Scene();", "G.crLights=[];G.scene=new THREE.Scene();if(S.set.gfx>=1)G.scene.environment=envTex();", 'envuse')
s = rep(s, "mat.userData.det=1;\n", "mat.userData.det=1;if(mat.metalness>0.5)mat.envMapIntensity=1.5;\n", 'metal')
# with an environment map on, three.js #defines r0 r1 r4 r5 r6 (and v*, m*) in every standard shader: props v180 used r1
s = rep(s, "vec3 r1=cross(sY,normal);vec3 r2=cross(normal,sX);float fD=dot(sX,r1)*", "vec3 dR1=cross(sY,normal);vec3 dR2=cross(normal,sX);float fD=dot(sX,dR1)*", 'r1a')
s = rep(s, "(dHd.x*r1+dHd.y*r2));}", "(dHd.x*dR1+dHd.y*dR2));}", 'r1b')
# ---- outline -> ambient occlusion
s = rep(s, "strength:{value:0.9},", "uAO:{value:1.0},uProj:{value:new THREE.Vector2(1,1)},", 'uni')
s = rep(s, "uniform float strength;", "uniform float uAO;uniform vec2 uProj;", 'decl')
s = rep(s, "return -perspectiveDepthToViewZ(d,near,far);}void main(){", "return -perspectiveDepthToViewZ(d,near,far);}vec3 vp(vec2 uv){float z=vz(uv);return vec3((uv*2.0-1.0)*uProj*z,-z);}void main(){", 'vp')
OLD = ("float zc=vz(vUv);vec2 px=1.0/res;float zl=vz(vUv-vec2(px.x,0.)),zr=vz(vUv+vec2(px.x,0.)),zu=vz(vUv+vec2(0.,px.y)),zd=vz(vUv-vec2(0.,px.y));"
       "float e=(abs(zc-zl)+abs(zc-zr)+abs(zc-zu)+abs(zc-zd))/max(zc,0.2);float edge=smoothstep(0.035,0.09,e);if(zc>far*0.95)edge=0.0;float fade=1.0-smoothstep(25.0,60.0,zc);col.rgb*=1.0-edge*strength*fade;")
NEW = ("float zc=vz(vUv);if(uAO>0.0&&zc<far*0.9){vec2 px=1.0/res;vec3 p=vec3((vUv*2.0-1.0)*uProj*zc,-zc);"
       "vec3 pl=vp(vUv-vec2(px.x,0.)),pr=vp(vUv+vec2(px.x,0.)),pu=vp(vUv+vec2(0.,px.y)),pd=vp(vUv-vec2(0.,px.y));"
       "vec3 ddx=abs(pr.z-p.z)<abs(p.z-pl.z)?pr-p:p-pl;vec3 ddy=abs(pu.z-p.z)<abs(p.z-pd.z)?pu-p:p-pd;vec3 n=normalize(cross(ddx,ddy));"
       "float R=0.75;vec2 ruv=min(vec2(R)/(2.0*uProj*zc),vec2(0.1));float ign=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(0.06711056,0.00583715))));float occ=0.0;"
       "for(int i=0;i<16;i++){float fi=float(i);float a=fi*2.399963+ign*6.2832;vec3 v=vp(vUv+vec2(cos(a),sin(a))*sqrt((fi+0.5)/16.0)*ruv)-p;float vv=dot(v,v);"
       "occ+=max(1.0-vv/(R*R),0.0)*max(dot(v,n)-0.004*zc-0.008,0.0)*inversesqrt(vv+0.0004);}"
       "float ao=clamp(1.0-occ*uAO*0.3,0.0,1.0);ao=mix(ao,1.0,smoothstep(16.0,36.0,zc));float aL=dot(col.rgb,vec3(0.3,0.59,0.11));col.rgb*=mix(ao,1.0,smoothstep(0.5,0.95,aL));}")
s = rep(s, OLD, NEW, 'ao')
s = rep(s, "float vig=length(vUv-0.5);", "float vig=length(vUv-0.5);col.rgb*=1.0-0.2*smoothstep(0.36,0.8,vig);", 'vig')
# creatures: the coloured glow round their outline is cut to a faint sheen, except the ones that are meant to glow
s = rep(s, "sh.uniforms.uRimS={value:cfg.rs};", "sh.uniforms.uRimS={value:cfg.rs*(cfg.pulse?1:0.35)};", 'rim')
wr('p4.js', s)

s = rd('p7.js')
s = rep(s, "if(G.edgePass)G.edgePass.uniforms.tDepth.value=G.composer.readBuffer.depthTexture;",
        "if(G.edgePass){const eu=G.edgePass.uniforms,tf=Math.tan(G.cam.fov*Math.PI/360);eu.tDepth.value=G.composer.readBuffer.depthTexture;eu.uProj.value.set(tf*G.cam.aspect,tf);}", 'proj')
wr('p7.js', s)
print('patched')

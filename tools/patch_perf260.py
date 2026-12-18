# perf v260: the game drew every floor of a site every frame (and again for each shadow pass).
#  - cullFloors(): only the floor the camera is on is drawn, plus the next one while you are between floors, near a
#    stairwell or near a hole in the floor. Lights are moved out of the floor groups first, so hiding a floor never
#    changes the light count (that would recompile every shader).
#  - the ceiling-lamp shadow (six passes) is refreshed every third frame, or at once when it jumps to another lamp.
#  - blood for the first hit is generated with the level, not at the moment you are hit.
# Idempotent. Run from dead-air/:  python tools/patch_perf260.py && python build.py
import io, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def rd(n): return io.open(os.path.join(ROOT, 'src', n), encoding='utf-8').read()
def wr(n, s): io.open(os.path.join(ROOT, 'src', n), 'w', encoding='utf-8', newline='').write(s)
def rep(s, a, b, tag):
    if b in s: return s
    assert s.count(a) == 1, (tag, s.count(a))
    return s.replace(a, b)
CULL = r'''/* ---- perf v260 ---- */
const _cfV=new THREE.Vector3(),_cfL=new THREE.Vector3();let _cfN=0;
function cullFloors(){const m=G.map;if(!m||!m.layers||!m.layers[0]||!m.layers[0].grp||m.layers[0].grp.parent!==G.scene)return;
  if(m._lit!==G.scene){m._lit=G.scene;m._warm=0;/* lights live in the scene, not in a floor: hiding a floor must not change how many there are */for(const lay of m.layers){const ls=[];lay.grp.traverse(o=>{if(o.isLight)ls.push(o);});for(const l of ls){G.scene.attach(l);if(l.target&&l.target.parent&&l.target.parent!==G.scene)G.scene.attach(l.target);}}}
  G.cam.getWorldPosition(_cfV);const cy=_cfV.y-1.5;let ck=0,bd=1e9;for(let k=0;k<m.L;k++){const d=Math.abs(layerY(k)-cy);if(d<bd){bd=d;ck=k;}}
  const vis=[];for(let k=0;k<m.L;k++)vis[k]=k===ck;
  if(bd>1.2){const o=cy<layerY(ck)?ck+1:ck-1;if(o>=0&&o<m.L)vis[o]=true;}
  /* a stairwell only shows the other floor from close to it (the slab between floors is 5.6 m thick) */for(const st of m.stairs){if(st.k!==ck&&st.k+1!==ck)continue;const ax=(st.x+0.5)*CELL,az=(st.z+0.5)*CELL,t=clamp(((_cfV.x-ax)*st.dx+(_cfV.z-az)*st.dz)/(3*CELL),0,1);if(dist2(ax+st.dx*3*CELL*t,az+st.dz*3*CELL*t,_cfV.x,_cfV.z)<9){vis[st.k]=true;if(st.k+1<m.L)vis[st.k+1]=true;}}
  for(const k of [ck-1,ck]){if(k<0||k>=m.L-1)continue;const br=m.layers[k].broken;if(!br)continue;for(const key in br){const c=key.split(',');if(dist2((+c[0]+0.5)*CELL,(+c[1]+0.5)*CELL,_cfV.x,_cfV.z)<9){vis[k]=true;vis[k+1]=true;}}}
  /* the first frames draw everything once, behind the loading fade, so no floor has to be uploaded mid-game */m._warm=(m._warm||0)+1;for(let k=0;k<m.L;k++)m.layers[k].grp.visible=m._warm<4||!!vis[k];
  const sl=G.shadowLamp;if(sl&&sl.castShadow){sl.shadow.autoUpdate=false;if(!_cfL.equals(sl.position)||(++_cfN%3)===0){sl.shadow.needsUpdate=true;_cfL.copy(sl.position);}}}
'''
s = rd('p7.js')
s = rep(s, "function renderFrame(){", CULL + "function renderFrame(){if(G.state==='play')cullFloors();", 'cull')
wr('p7.js', s)
s = rd('p4.js')
s = rep(s, "if(k===0)G.bloodFx=[];", "if(k===0){G.bloodFx=[];for(let v=0;v<3;v++){bloodMat('drops',v);bloodMat('splat',v);}}", 'warm')
wr('p4.js', s)
print('patched')

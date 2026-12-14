# v140: architecture kit. Every site gets modelled skirting / dado / cornice runs, pilasters, a real ceiling structure,
# wall fittings, floor clutter and stair steps, instanced along the generated walls from models/kit/kit.glb. Idempotent.
import os
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
def rd(n): return open(os.path.join(D, 'src', n), encoding='utf-8').read()
def wr(n, s): open(os.path.join(D, 'src', n), 'w', encoding='utf-8', newline='').write(s)
def rep(s, a, b, tag):
    if b in s: return s
    assert s.count(a) == 1, '%s: anchor found %d times' % (tag, s.count(a))
    return s.replace(a, b)

ARCH_JS = r"""/* ================= ARCHITECTURE KIT (v140) =================
   per site: [skirting, mid-wall run, top run, pilaster, ceiling module, wall fittings, floor clutter] -> pieces a_<type>_<name> in kit.glb */
const ARCH={
 annex:['board','dado','cove','','grid','board clock extinguisher exit vent fusebox radiator phone','papers rubble cables'],
 hotel:['board','wain','cornice','classic','coffer','sconce picture mirror hooks radiator clock','rug papers stain'],
 greywater:['curb','tile','conduit','pipes','pipes','valve vent fusebox cables extinguisher','drain rubble cables stain'],
 pinecrest:['board','wain','wood','timber','wood','hooks shelf picture candles radiator board','rug leaves papers'],
 cinder:['curb','stripe','girder','ibeam','truss','fusebox extinguisher cables vent valve exit','hazard rubble cables stain'],
 funland:['board','stripe','cornice','classic','grid','mirror exit clock sconce phone board','papers rubble stain'],
 saltmine:['plinth','','wood','timber','wood','candles cables hooks fusebox','rubble rails bones'],
 verity:['cove','tile','cove','','grid','extinguisher clock exit board vent phone hooks','papers stain drain'],
 site9:['curb','stripe','conduit','concrete','duct','fusebox vent valve cables exit extinguisher phone','hazard rubble cables stain'],
 bunker:['curb','','conduit','concrete','beams','fusebox vent cables exit phone bars board','hazard rubble cables'],
 school:['board','dado','cove','','grid','board clock hooks extinguisher exit radiator shelf','papers rubble'],
 warehouse:['curb','stripe','girder','ibeam','truss','fusebox extinguisher exit cables board vent','hazard rubble cables'],
 metro:['cove','tile','conduit','concrete','beams','exit clock phone board vent fusebox','papers rubble stain drain'],
 cannery:['curb','tile','tray','pipes','duct','valve fusebox extinguisher hooks vent cables','drain stain hazard cables'],
 orbital:['kick','stripe','tray','rib','ship','porthole fusebox vent cables exit valve','cables hazard'],
 vestry:['plinth','wain','stone','stone','vault','candles picture hooks bars shelf','rug leaves rubble'],
 zoo:['plinth','stripe','conduit','brick','beams','bars fusebox vent cables hooks extinguisher board','leaves drain stain rubble'],
 mall:['board','stripe','cornice','classic','grid','mirror exit clock phone board extinguisher','papers rubble stain'],
 lighthouse:['board','rail','wood','brick','wood','lifering hooks shelf porthole candles radiator','rug papers leaves'],
 ferry:['kick','rail','tray','rib','ship','porthole lifering valve fusebox extinguisher cables','cables drain stain'],
 theatre:['board','wain','cornice','classic','coffer','sconce mirror picture hooks clock exit','rug papers'],
 studio:['board','stripe','tray','','duct','board clock exit fusebox cables phone extinguisher','cables papers'],
 icelab:['kick','stripe','conduit','rib','duct','fusebox valve vent extinguisher phone exit hooks','cables drain hazard'],
 observatory:['board','wain','cornice','classic','coffer','shelf clock picture sconce board radiator','papers rug'],
 prison:['curb','stripe','conduit','brick','beams','bars fusebox phone extinguisher vent hooks','stain drain rubble'],
 oilrig:['kick','rail','girder','ibeam','pipes','valve lifering fusebox extinguisher cables exit','hazard cables drain stain'],
 reactor:['kick','stripe','tray','pipes','pipes','valve fusebox exit extinguisher cables vent','hazard cables drain'],
 ossuary:['plinth','','stone','stone','vault','niche candles bars','bones rubble leaves stain'],
 zero:['curb','stripe','tray','concrete','truss','fusebox vent valve cables exit bars','hazard cables rubble stain']};
const ARCH_DROP={wood:0.2,vault:0.3,truss:0.14,ship:0.26,coffer:0.27};/* how far the lamps hang below the ceiling so they sit under the structure */
function archStyle(map){return ARCH[map.loc.id]||ARCH.annex;}
function kitParts(name){const c=Assets._kp||(Assets._kp={});if(c[name])return c[name];const o=Assets.node('kit',name);const out=[];
  if(o){o.updateMatrixWorld(true);const inv=new THREE.Matrix4().copy(o.matrixWorld).invert();o.traverse(m=>{if(m.isMesh){const g=m.geometry.clone();g.applyMatrix4(new THREE.Matrix4().multiplyMatrices(inv,m.matrixWorld));out.push({geo:g,mat:m.material});}});}
  return c[name]=out;}
/* the kit's k_wall / k_trim / k_floor / k_ceil materials take the site palette */
function archMat(src,pal){const c=G.archMats||(G.archMats={});if(c[src.uuid])return c[src.uuid];const m=src.clone(),n=src.name;
  if(n==='k_wall')m.color.set(pal.wall);else if(n==='k_wall_d')m.color.set(pal.wall).multiplyScalar(0.6);else if(n==='k_trim')m.color.set(pal.trim).multiplyScalar(0.8);else if(n==='k_floor')m.color.set(pal.floor);else if(n==='k_ceil')m.color.set(pal.ceil);
  return c[src.uuid]=m;}
function archInstances(name,a,pal,parent,cast){const parts=kitParts(name),n=a.length/6;if(!parts.length||!n)return;const dm=new THREE.Object3D();
  for(const p of parts){const im=new THREE.InstancedMesh(p.geo,archMat(p.mat,pal),n);im.frustumCulled=false;im.receiveShadow=true;im.castShadow=!!cast;
    for(let i=0;i<n;i++){dm.position.set(a[i*6],a[i*6+1],a[i*6+2]);dm.rotation.set(0,a[i*6+3],0);dm.scale.set(a[i*6+4],a[i*6+5],1);dm.updateMatrix();im.setMatrixAt(i,dm.matrix);}parent.add(im);}}
function buildArch(map,k,lay,grp,y){if(!Assets.g.kit)return;const st=archStyle(map),pal=map.loc.pal;const feats=st[5].split(' '),floors=st[6].split(' ');
  const ag=new THREE.Group();ag.name='arch'+k;grp.add(ag);lay.arch=ag;const inst={};const put=(name,x,yy,z,ry,sx,sy)=>{(inst[name]||(inst[name]=[])).push(x,yy,z,ry,sx||1,sy||1);};
  const W=map.W,H=map.H;const cellAt=(x,z)=>{const cx=Math.floor(x/CELL),cz=Math.floor(z/CELL);return cx<0||cz<0||cx>=W||cz>=H?T_VOID:lay.cells[cz*W+cx];};const inside=c=>c===T_ROOM||c===T_CORR;
  const hsh=(a,b,c)=>{let n=Math.imul(Math.round(a*8)|0,73856093)^Math.imul(Math.round(b*8)|0,19349663)^Math.imul((c+k*31+(map.seed|0))|0,83492791);n=Math.imul(n^(n>>>13),1274126177);n^=n>>>16;return (n>>>0)/4294967296;};
  /* where walls are, sampled every 25 cm: a pilaster only goes where there is wall behind both of its halves */
  const occ=new Set(),ok=(x,z,r)=>Math.round(x*4)+','+Math.round(z*4)+','+r;
  for(const w of lay.walls){const n=Math.round(w.len/0.25);for(let i=0;i<=n;i++){const t=-w.len/2+i*0.25;occ.add(ok(w.x+(w.rot===1?0:t),w.z+(w.rot===1?t:0),w.rot));}}
  const pilSeen=new Set();
  for(const w of lay.walls){if(w.win)continue;const tx=w.rot===1?0:1,tz=w.rot===1?1:0;
    for(const s of [1,-1]){const nx=w.rot===1?s:0,nz=w.rot===1?0:s;if(!inside(cellAt(w.x+nx*0.6,w.z+nz*0.6)))continue;
      const px=w.x+nx*0.12,pz=w.z+nz*0.12,ry=w.rot===1?s*Math.PI/2:(s>0?0:Math.PI);
      if(st[0])put('a_base_'+st[0],px,y,pz,ry,w.len);if(st[1])put('a_mid_'+st[1],px,y,pz,ry,w.len);if(st[2])put('a_top_'+st[2],px,y,pz,ry,w.len);
      if(st[3])for(const e of [-1,1]){const ex=w.x+tx*e*w.len/2,ez=w.z+tz*e*w.len/2,along=(w.rot===1?ez:ex)/CELL;if(Math.abs(along-Math.round(along))>0.01)continue;
        const key=ok(ex,ez,nx+','+nz);if(pilSeen.has(key))continue;
        const straight=occ.has(ok(ex+tx*0.25,ez+tz*0.25,w.rot))&&occ.has(ok(ex-tx*0.25,ez-tz*0.25,w.rot)),corner=occ.has(ok(ex+nx*0.25,ez+nz*0.25,1-w.rot));if(!straight&&!corner)continue;
        pilSeen.add(key);put('a_pil_'+st[3],ex+nx*0.12,y,ez+nz*0.12,ry);}
      if(w.len>=CELL-0.01&&hsh(px,pz,1)<0.36){const f=feats[Math.floor(hsh(px,pz,2)*feats.length)],off=(hsh(px,pz,3)<0.5?-1:1)*1.7;put('a_feat_'+f,px+tx*off,y,pz+tz*off,ry);}
    }}
  for(let z=0;z<H;z++)for(let x=0;x<W;x++){const c=lay.cells[z*W+x];if(!inside(c))continue;const cx=(x+0.5)*CELL,cz=(z+0.5)*CELL;
    put('a_ceil_'+st[4],cx,y+WALL_H,cz,st[4]==='grid'?Math.floor(hsh(cx,cz,10)*4)*Math.PI/2:0);
    if(hsh(cx,cz,4)<0.17){let f=floors[Math.floor(hsh(cx,cz,5)*floors.length)];const q=Math.floor(hsh(cx,cz,6)*4)*Math.PI/2;
      if(f==='rails'){const ax=inside(cellAt(cx-CELL,cz))&&inside(cellAt(cx+CELL,cz)),az=inside(cellAt(cx,cz-CELL))&&inside(cellAt(cx,cz+CELL));if(c===T_CORR&&ax!==az){put('a_floor_rails',cx,y+0.005,cz,ax?0:Math.PI/2);continue;}f=floors[0];}
      if(f==='rug'&&c!==T_ROOM)f=floors[1]||floors[0];
      const tidy=f==='rug'||f==='hazard';put('a_floor_'+f,cx+(hsh(cx,cz,7)-0.5)*(tidy?1.2:3.4),y+0.005,cz+(hsh(cx,cz,8)-0.5)*(tidy?1.2:3.4),tidy?q:hsh(cx,cz,9)*TAU);}}
  for(const name in inst)archInstances(name,inst[name],pal,ag,S.set.gfx>=3&&/^a_pil_/.test(name));}
"""

s = rd('p4.js')
s = rep(s, "home:'home/house.glb'}", "home:'home/house.glb',kit:'kit/kit.glb'}", 'files')
s = s.replace("+'?v=13'", "+'?v=16'").replace("+'?v=14'", "+'?v=16'").replace("+'?v=15'", "+'?v=16'")
s = rep(s, "o=g.scene.children.find(c=>c.name.indexOf('window')===0);return o;}", "o=g.scene.children.find(c=>c.name.indexOf('window')===0);if(!o&&lib==='props'&&this.g.kit)o=this.g.kit.scene.getObjectByName(name);return o;}", 'node')
assert s.count('function clearScene(){') == 1
if '/* ================= ARCHITECTURE KIT (v140)' in s:                      # re-runnable: the block is replaced whole
    i = s.index('/* ================= ARCHITECTURE KIT (v140)'); s = s[:i] + s[s.index('function clearScene(){'):]
s = s.replace('function clearScene(){', ARCH_JS + 'function clearScene(){')
s = rep(s, "if(G.scene){G.scene.traverse(o=>{if(o.geometry&&o.userData.own)o.geometry.dispose();});}", "if(G.scene){G.scene.traverse(o=>{if(o.geometry&&o.userData.own)o.geometry.dispose();if(o.isInstancedMesh)o.dispose();});}G.archMats={};", 'clear')
s = rep(s, "  clearScene();const sc=G.scene,pal=map.loc.pal;", "  clearScene();const sc=G.scene,pal=map.loc.pal;const adrop=Assets.g.kit?(ARCH_DROP[archStyle(map)[4]]||0):0;", 'adrop')
s = rep(s, "grp.add(wm);grp.add(tm);", "grp.add(wm);if(!Assets.g.kit)grp.add(tm);", 'trim')
s = rep(s, "lm.position.set(l.x,y+WALL_H,l.z);lm.rotation.y=Math.random()<0.5?0:Math.PI/2;", "lm.position.set(l.x,y+WALL_H-adrop,l.z);lm.rotation.y=Math.random()<0.5?0:Math.PI/2;", 'lamp')
s = rep(s, "gs.position.set(l.x,y+WALL_H-0.35,l.z);", "gs.position.set(l.x,y+WALL_H-0.35-adrop,l.z);", 'glow')
s = rep(s, "em.position.set(l.x+0.8,y+WALL_H,l.z);", "em.position.set(l.x+0.8,y+WALL_H-adrop,l.z);", 'elamp')
s = rep(s, "ramp.rotation.x=Math.atan2(LAYER_GAP,3*CELL);sc.add(ramp);",
        "ramp.rotation.x=Math.atan2(LAYER_GAP,3*CELL);sc.add(ramp);"
        "if(Assets.g.kit){/* real steps over the ramp the player actually walks on */ramp.position.y-=0.32;const sa=[];for(let i=0;i<40;i++){const d=0.45*(i+0.5)-9;sa.push(cx+st.dx*d,y-0.225*(i+0.5),cz+st.dz*d,yaw,CELL-0.5,2.2);}archInstances('a_step',sa,pal,sc,false);}", 'steps')
s = rep(s, "buildDecals(map,k,lay,grp,y);buildHazards(map,k,lay,grp,y);", "buildDecals(map,k,lay,grp,y);buildHazards(map,k,lay,grp,y);buildArch(map,k,lay,grp,y);", 'call')
s = rep(s, "pm.position.set(p.x,y,p.z);pm.rotation.y=p.rot;grp.add(pm);p.mesh=pm;", "pm.position.set(p.x,y,p.z);pm.rotation.y=p.rot;pm.traverse(m=>{if(m.isMesh&&m.material&&/^k_(wall|wall_d|trim|floor|ceil)$/.test(m.material.name))m.material=archMat(m.material,pal);});grp.add(pm);p.mesh=pm;", 'propmat')
wr('p4.js', s)

s = rd('p7.js')
s = rep(s, "/* particles */if(G.dust&&G.dustU){", "/* only the floor you are on (and the one you are climbing to) draws its fittings */if(G.map&&G.map.layers)for(let k=0;k<G.map.layers.length;k++){const a=G.map.layers[k].arch;if(a)a.visible=Math.abs(G.cam.position.y-1.6-layerY(k))<LAYER_GAP*0.95;}\n    /* particles */if(G.dust&&G.dustU){", 'vis')
wr('p7.js', s)
print('patched')

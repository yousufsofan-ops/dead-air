# fall v290: falling through a weak floor.
# It was a jump cut: the floor tile vanished and you were placed under the ceiling of the floor below with a
# chromatic-aberration burst to hide it, the crack decal stayed floating over the hole and the 5.6 m between the two
# floors was open void. Now you actually fall the whole way (about a second), the crack goes with the tile, and the
# hole is a concrete shaft. The hit you take is the same as before (9).
# Also warmWorld(): at the end of loading, everything in the level is drawn once with culling off, so shaders, meshes
# and textures are on the GPU before you can move (walking into a new area used to stall for up to a second).
# Idempotent. Needs patch_perf260. Run from dead-air/:  python tools/patch_fall290.py && python build.py
import io, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def rd(n): return io.open(os.path.join(ROOT, 'src', n), encoding='utf-8').read()
def wr(n, s): io.open(os.path.join(ROOT, 'src', n), 'w', encoding='utf-8', newline='').write(s)
def rep(s, a, b, tag):
    if b in s: return s
    assert s.count(a) == 1, (tag, s.count(a))
    return s.replace(a, b)
s = rd('p4.js')
# the fall itself
s = rep(s, "const nk=P.k+1;P.k=nk;P.pos.y=layerY(nk)+WALL_H-P.eye-0.15;P.vel.y=-7.5;P.onGround=false;P.camSnap=true;toast('THE FLOOR GAVE WAY','big');G.fx.glitch=Math.max(G.fx.glitch,0.5);",
        "const nk=P.k+1;P.k=nk;/* v290: a real fall, not a jump cut */P.fallThru=nk;P.fellFloor=true;P.pos.y-=0.2;P.vel.y=-2.5;P.onGround=false;toast('THE FLOOR GAVE WAY','big');G.fx.shake+=0.6;", 'fall')
s = rep(s, "/* ceiling */const ceil=layerY(P.k)+WALL_H-0.1;if(!stairAtPos(",
        "/* ceiling */const ceil=layerY(P.k)+WALL_H-0.1;if(P.fallThru!=null&&(P.onGround||P.pos.y+P.eye<ceil-0.05))P.fallThru=null;if(P.fallThru==null&&!stairAtPos(", 'ceil')
s = rep(s, "/* layer */const st=stairAtPos(G.map,P.k,P.pos.x,P.pos.z);if(st){", "/* layer */const st=stairAtPos(G.map,P.k,P.pos.x,P.pos.z);if(P.fallThru!=null){/* still dropping through the slab */}else if(st){", 'layer')
s = rep(s, "if(P.pos.y<=g){if(P.vel.y<-9){hurt(Math.min(40,(-P.vel.y-9)*5),'fall');}",
        "if(P.pos.y<=g){if(P.fellFloor){P.fellFloor=false;if(P.vel.y<-9){hurt(9,'fall');Aud.impact(0.8,P.pos);P.landT=0.3;G.fx.shake+=0.5;P.vel.y=0;}}if(P.vel.y<-9){hurt(Math.min(40,(-P.vel.y-9)*5),'fall');}", 'land')
s = rep(s, "P.minHp=101;P.minHpSrc=null;", "P.minHp=101;P.minHpSrc=null;P.fallThru=null;P.fellFloor=false;", 'reset')
# the hole: crack decal goes, shaft walls appear
s = rep(s, "p.rotation.x=-Math.PI/2;p.renderOrder=3;p.userData.own=true;grp.add(p);}\n  for(const r of lay.rooms){if(!r.gas)continue;",
        "p.rotation.x=-Math.PI/2;p.renderOrder=3;p.userData.own=true;grp.add(p);lay.crack=lay.crack||{};lay.crack[w[0]+','+w[1]]=p;}\n  for(const r of lay.rooms){if(!r.gas)continue;", 'crack')
s = rep(s, "const p=new THREE.Vector3((cx+0.5)*CELL,layerY(k),(cz+0.5)*CELL);if(!silent){Aud.impact(1,p);",
        "if(lay.crack&&lay.crack[key])lay.crack[key].visible=false;\n  /* line the hole: the slab between two floors is 5.6 m thick */if(below&&G.mats&&G.mats.ceilMat){const top=layerY(k)-0.06,bot=layerY(k+1)+WALL_H+0.12,h=top-bot,mx=(cx+0.5)*CELL,mz=(cz+0.5)*CELL;for(const [w,d,ox,oz] of [[CELL,0.2,0,-CELL/2],[CELL,0.2,0,CELL/2],[0.2,CELL,-CELL/2,0],[0.2,CELL,CELL/2,0]]){const sw=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),G.mats.ceilMat);sw.position.set(mx+ox,bot+h/2,mz+oz);sw.userData.own=true;G.scene.add(sw);}}\n"
        "  const p=new THREE.Vector3((cx+0.5)*CELL,layerY(k),(cz+0.5)*CELL);if(!silent){Aud.impact(1,p);", 'shaft')
wr('p4.js', s)
s = rd('p7.js')
WARM = r'''/* ---- v290: put the whole level on the GPU while the loading card is still up ---- */
function warmWorld(){try{const m=G.map,sc=G.scene;if(!m||!sc)return;const off=[],hid=[];
  sc.traverse(o=>{if(o.isLight)return;if(!o.visible){let lit=false;o.traverse(c=>{if(c.isLight)lit=true;});if(!lit){o.visible=true;hid.push(o);}}if(o.frustumCulled&&(o.isMesh||o.isPoints||o.isSprite||o.isLine)){o.frustumCulled=false;off.push(o);}});
  G.ren.compile(sc,G.cam);renderFrame();
  for(const o of off)o.frustumCulled=true;for(const o of hid)o.visible=false;}catch(e){console.warn('warm',e);}}
'''
s = rep(s, "/* ---- perf v260 ---- */", WARM + "/* ---- perf v260 ---- */", 'warmfn')
s = rep(s, "for(const id in MP.players){if(+id!==P.id)createAvatar(+id,MP.players[id]);}\n    setTimeout(()=>{showScreen(null);", "for(const id in MP.players){if(+id!==P.id)createAvatar(+id,MP.players[id]);}\n    warmWorld();\n    setTimeout(()=>{showScreen(null);", 'warmcall')
wr('p7.js', s)
print('patched')

"""Hazards (weak floors, gas rooms, live wires), the Polaroid camera, vending machines in safe rooms."""
import os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'src')
def rd(f): return open(os.path.join(SRC, f), encoding='utf-8').read()
def wr(f, s): open(os.path.join(SRC, f), 'w', encoding='utf-8').write(s)
def rep(fn, a, b):
    s = rd(fn)
    if b in s: print('already', fn, a[:40]); return
    if a not in s: raise SystemExit('MISSING in ' + fn + ': ' + a[:90])
    wr(fn, s.replace(a, b, 1))

# ================= GENERATION (p3): weak tiles, gas rooms, wires, vending machines =================
rep('p3.js', "  /* every floor gets somewhere to hide",
r"""  /* hazards: cracked floor tiles (fall through), one gas room per lower floor, live cables in corridors; vending machines in breather rooms */
  for(let k=0;k<map.L;k++){const lay=map.layers[k];const rh=mulberry((map.seed||1)*53+k*4099+5);lay.weak=[];lay.wires=[];
    const okCell=(cx,cz)=>{const c=lay.cells[cz*map.W+cx];if(c!==T_ROOM&&c!==T_CORR)return false;if(lay.stairAt[cz*map.W+cx])return false;for(let dz=-1;dz<=1;dz++)for(let dx=-1;dx<=1;dx++){const i=(cz+dz)*map.W+cx+dx;if(i>=0&&i<lay.cells.length&&lay.stairAt[i])return false;}const rid=lay.room[cz*map.W+cx];const r=lay.rooms.find(q=>q.id===rid);if(r&&r.safe)return false;if(k===0&&dist2((cx+0.5)*CELL,(cz+0.5)*CELL,map.van.x,map.van.z)<14)return false;return true;};
    if(k<map.L-1){const n=2+Math.floor(rh()*2);for(let t=0;t<60&&lay.weak.length<n;t++){const cx=Math.floor(rh()*map.W),cz=Math.floor(rh()*map.H);if(!okCell(cx,cz))continue;if(lay.weak.some(w=>Math.abs(w[0]-cx)+Math.abs(w[1]-cz)<3))continue;const below=map.layers[k+1].cells[cz*map.W+cx];if(below!==T_ROOM&&below!==T_CORR)continue;lay.weak.push([cx,cz]);}}
    if(k>=1&&rh()<0.7){const cands=lay.rooms.filter(r=>r.type!=='hall'&&r.type!=='vault'&&!r.safe&&r.w*r.h>=4&&!(map.deepRoom&&map.deepRoom.id===r.id&&map.deepRoom.k===k));if(cands.length){cands[Math.floor(rh()*cands.length)].gas=true;}}
    {const n=1+(k>=1?1:0);for(let t=0;t<60&&lay.wires.length<n;t++){const cx=Math.floor(rh()*map.W),cz=Math.floor(rh()*map.H);if(lay.cells[cz*map.W+cx]!==T_CORR||!okCell(cx,cz))continue;const ox=(rh()<0.5?-1:1)*1.9,oz=(rh()-0.5)*2.5;lay.wires.push({x:(cx+0.5)*CELL+(rh()<0.5?ox:oz),z:(cz+0.5)*CELL+(rh()<0.5?oz:ox),k});}}}
  for(const sr of map.safeRooms){const lay=map.layers[sr.k];const r=lay.rooms.find(q=>q.id===sr.id);if(!r)continue;const rv=mulberry((map.seed||1)*17+sr.k*331+9);const side=Math.floor(rv()*4);const px=side===0?r.x*CELL+0.55:side===1?(r.x+r.w)*CELL-0.55:(r.x+0.8+rv()*(r.w-1.6))*CELL;const pz=side===2?r.z*CELL+0.55:side===3?(r.z+r.h)*CELL-0.55:(r.z+0.8+rv()*(r.h-1.6))*CELL;if(map.props.some(p=>p.k===sr.k&&dist2(p.x,p.z,px,pz)<1.6))continue;const rot=side===0?Math.PI/2:side===1?-Math.PI/2:side===2?0:Math.PI;map.props.push({n:'cabinet',vend:true,x:px,z:pz,k:sr.k,rot,id:'p'+map.props.length,room:r.id});}
  /* every floor gets somewhere to hide""")

# ================= WORLD (p4) =================
# floor/ceiling instance index maps so tiles can be punched out
rep('p4.js', "const fm=new THREE.InstancedMesh(tileGeo,floorMat,fl.length);fm.receiveShadow=true;fl.forEach((c,i)=>{v3.set((c[0]+0.5)*CELL,y-0.06,(c[1]+0.5)*CELL);q.identity();s3.set(1,1,1);m4.compose(v3,q,s3);fm.setMatrixAt(i,m4);});grp.add(fm);",
            "const fm=new THREE.InstancedMesh(tileGeo,floorMat,fl.length);fm.receiveShadow=true;lay.fm=fm;lay.fmIdx={};fl.forEach((c,i)=>{lay.fmIdx[c[0]+','+c[1]]=i;v3.set((c[0]+0.5)*CELL,y-0.06,(c[1]+0.5)*CELL);q.identity();s3.set(1,1,1);m4.compose(v3,q,s3);fm.setMatrixAt(i,m4);});grp.add(fm);")
rep('p4.js', "const cm=new THREE.InstancedMesh(tileGeo,ceilMat,ce.length);ce.forEach((c,i)=>{v3.set((c[0]+0.5)*CELL,y+WALL_H+0.06,(c[1]+0.5)*CELL);q.identity();m4.compose(v3,q,s3);cm.setMatrixAt(i,m4);});grp.add(cm);",
            "const cm=new THREE.InstancedMesh(tileGeo,ceilMat,ce.length);lay.cm=cm;lay.cmIdx={};ce.forEach((c,i)=>{lay.cmIdx[c[0]+','+c[1]]=i;v3.set((c[0]+0.5)*CELL,y+WALL_H+0.06,(c[1]+0.5)*CELL);q.identity();m4.compose(v3,q,s3);cm.setMatrixAt(i,m4);});grp.add(cm);")
# hazard visuals + vending sign, after props
rep('p4.js', "p.mesh=pm;G.props.push(p);}\n    buildDecals(map,k,lay,grp,y);", "p.mesh=pm;G.props.push(p);if(p.vend){grp.add(stairSign('VEND · FEED IT LOOT','#5fd3c4',p.x,y+2.45,p.z));const vl=new THREE.PointLight(0x5fd3c4,0.5,5,2);vl.position.set(p.x,y+1.6,p.z);grp.add(vl);}}\n    buildDecals(map,k,lay,grp,y);buildHazards(map,k,lay,grp,y);")
rep('p4.js', "const _signTex={};",
r"""function buildHazards(map,k,lay,grp,y){try{G.wires=G.wires||[];G.gasRooms=G.gasRooms||[];
  for(const w of lay.weak||[]){const m=new THREE.MeshStandardMaterial({map:decalTex('crack',w[0]*131+w[1]*7+k),transparent:true,depthWrite:false,roughness:0.9,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-2});const p=new THREE.Mesh(new THREE.PlaneGeometry(CELL*0.95,CELL*0.95),m);p.position.set((w[0]+0.5)*CELL,y+0.014,(w[1]+0.5)*CELL);p.rotation.x=-Math.PI/2;p.renderOrder=3;p.userData.own=true;grp.add(p);}
  for(const r of lay.rooms){if(!r.gas)continue;const w=r.w*CELL-0.3,d=r.h*CELL-0.3;const vol=new THREE.Mesh(new THREE.BoxGeometry(w,1.9,d),new THREE.MeshBasicMaterial({color:0x7fa83a,transparent:true,opacity:0.11,depthWrite:false,fog:false}));vol.position.set(r.cx,y+0.95,r.cz);vol.renderOrder=4;vol.userData.own=true;grp.add(vol);const gl=new THREE.PointLight(0x8fc04a,0.45,Math.max(w,d),2);gl.position.set(r.cx,y+1.2,r.cz);grp.add(gl);G.gasRooms.push({k,id:r.id,vol});}
  for(const wr of lay.wires||[]){const g=new THREE.Group();g.position.set(wr.x,y,wr.z);const cab=new THREE.Mesh(new THREE.BoxGeometry(0.05,1.7,0.05),new THREE.MeshStandardMaterial({color:0x111111,roughness:0.6}));cab.position.y=WALL_H-0.85;cab.rotation.z=0.18;g.add(cab);const tip=new THREE.Mesh(new THREE.SphereGeometry(0.05,6,6),new THREE.MeshBasicMaterial({color:0xcfe8ff}));tip.position.set(0.15,WALL_H-1.72,0);g.add(tip);const li=new THREE.PointLight(0x9fd0ff,0,4,2);li.position.set(0.15,WALL_H-1.6,0);g.add(li);const sp=glowSprite(0xbfe4ff,0.9,0.9);sp.position.copy(li.position);sp.visible=false;g.add(sp);grp.add(g);G.wires.push({x:wr.x,z:wr.z,k,li,sp,t:Math.random()*3,cool:0});}
  }catch(e){console.warn('hazards',e);}}
function breakFloor(k,cx,cz,silent){const lay=G.map.layers[k];if(!lay)return;const key=cx+','+cz;lay.broken=lay.broken||{};if(lay.broken[key])return;lay.broken[key]=true;const z0=new THREE.Matrix4().makeScale(0,0,0);if(lay.fm&&lay.fmIdx[key]!==undefined){lay.fm.setMatrixAt(lay.fmIdx[key],z0);lay.fm.instanceMatrix.needsUpdate=true;}const below=G.map.layers[k+1];if(below&&below.cm&&below.cmIdx[key]!==undefined){below.cm.setMatrixAt(below.cmIdx[key],z0);below.cm.instanceMatrix.needsUpdate=true;}
  const p=new THREE.Vector3((cx+0.5)*CELL,layerY(k),(cz+0.5)*CELL);if(!silent){Aud.impact(1,p);Aud.noise(0.8,0.5,p,{f:300});}G.fx.shake+=0.5;}
function hazardTick(dt){if(!G.map||P.dead||P.hidden||P.inVan)return;const lay=G.map.layers[P.k];if(!lay)return;
  /* weak floor: stand on a cracked tile and it gives */const cx=Math.floor(P.pos.x/CELL),cz=Math.floor(P.pos.z/CELL);const key=cx+','+cz;lay.broken=lay.broken||{};lay.weakT=lay.weakT||{};
  if(lay.weak&&P.onGround&&!lay.broken[key]&&lay.weak.some(w=>w[0]===cx&&w[1]===cz)){const was=lay.weakT[key]||0;const now=was+dt*(P.sprint?2.2:P.crouch?0.5:1);lay.weakT[key]=now;if(was<0.25&&now>=0.25){Aud.noise(0.25,0.35,null,{f:500});Aud.tone(90,0.25,'square',0.12,null,{slide:50,lp:300});G.fx.shake+=0.2;if(S.set.subs)subtitle('[the floor creaks]');}
    if(now>=1.0){breakFloor(P.k,cx,cz,false);if(MP.on)(mpHost()?bcast({t:'ev',k:'floorbreak',l:P.k,cx,cz}):sendAct({k:'floorbreak',l:P.k,cx,cz}));const nk=P.k+1;P.k=nk;P.pos.y=layerY(nk)+WALL_H-P.eye-0.15;P.vel.y=-2;P.onGround=false;P.camSnap=true;toast('🕳 THE FLOOR GAVE WAY','big');G.fx.glitch=Math.max(G.fx.glitch,0.5);emitNoise(P.pos,nk,0.9,'impact');hintOnce('weak','Cracked tiles give way. Crouch across them, or go around. You just fell a floor, and everything down here heard it.');}}
  else if(lay.weakT[key])lay.weakT[key]=Math.max(0,lay.weakT[key]-dt*0.5);
  /* gas */const rid=roomAt(G.map,P.k,P.pos.x,P.pos.z);const room=lay.rooms.find(q=>q.id===rid);const inGas=!!(room&&room.gas);P.gas=clamp((P.gas||0)+(inGas?dt/3:-dt/2),0,1);if(inGas){P.gasHurtT=(P.gasHurtT||0)+dt;P.coughT=(P.coughT||0)-dt;if(P.coughT<=0){P.coughT=2.2+Math.random();Aud.noise(0.18,0.35,null,{f:700,type:'bandpass',q:1.2});Aud.noise(0.12,0.25,null,{f:1200,type:'bandpass',q:1.5});emitNoise(P.pos,P.k,0.45,'cough');G.fx.shake+=0.1;}if(P.gasHurtT>4&&!(P.gasTick>G.t-1)){P.gasTick=G.t;hurt(2,'gas');}if(!G.mission.gasHint){G.mission.gasHint=true;setTimeout(()=>toast('☣ Gas. You are coughing, and coughing is loud. Get out of the green.','big'),400);}}else P.gasHurtT=0;
  /* live wires */for(const w of G.wires||[]){if(w.k!==P.k)continue;w.cool=Math.max(0,(w.cool||0)-dt);if(w.cool>0)continue;if(dist2(w.x,w.z,P.pos.x,P.pos.z)<0.6){w.cool=2;hurt(8,'wire');P.slow=1.6;if(P.hands)dropHands(true);G.fx.flicker=Math.max(G.fx.flicker,2);G.fx.glitch=Math.max(G.fx.glitch,0.6);Aud.tone(2600,0.12,'square',0.2,null,{slide:400});Aud.noise(0.3,0.5,null,{f:3000,type:'highpass'});emitNoise(P.pos,P.k,0.7,'impact');toast('⚡ LIVE WIRE');}}}
function wiresFx(dt){for(const w of G.wires||[]){w.t-=dt;if(w.t<=0){w.t=0.4+Math.random()*2.6;w.flash=0.12;if(w.k===P.k&&dist2(w.x,w.z,P.pos.x,P.pos.z)<160){const p=new THREE.Vector3(w.x,layerY(w.k)+1.3,w.z);Aud.noise(0.05,0.18,p,{f:4000,type:'highpass'});}}w.flash=Math.max(0,(w.flash||0)-dt);const on=w.flash>0;w.li.intensity=on?1.6:0;w.sp.visible=on;}}
const _signTex={};""")
rep('p4.js', "  else if(kind==='text'){const ph=", "  else if(kind==='crack'){x.lineCap='round';x.strokeStyle='rgba(12,12,14,0.85)';for(let s=0;s<5;s++){x.lineWidth=2+r()*3;x.beginPath();let px=128+(r()-0.5)*40,py=128+(r()-0.5)*40;x.moveTo(px,py);for(let i=0;i<6;i++){px+=(r()-0.5)*70;py+=(r()-0.5)*70;x.lineTo(px,py);}x.stroke();}x.fillStyle='rgba(40,38,34,0.35)';for(let i=0;i<30;i++){x.beginPath();x.arc(128+(r()-0.5)*160,128+(r()-0.5)*160,1+r()*5,0,6.28);x.fill();}}\n  else if(kind==='text'){const ph=")
rep('p4.js', "function clearScene(){G.ghosts=[];", "function clearScene(){G.ghosts=[];G.wires=[];G.gasRooms=[];")
rep('p4.js', "P.pitch=clamp(P.pitch,-0.45,0.45);}hideTick(dt)", "P.pitch=clamp(P.pitch,-0.45,0.45);}hideTick(dt);hazardTick(dt)")
rep('p5.js', "function updateLightsFx(dt){updateVanLock(dt);updateDissolve(dt);updateGhosts(dt);", "function updateLightsFx(dt){updateVanLock(dt);updateDissolve(dt);updateGhosts(dt);wiresFx(dt);")
rep('p5.js', "u.uBlind.value=P.blind>0?Math.min(1,P.blind/2):0;", "u.uBlind.value=Math.max(P.blind>0?Math.min(1,P.blind/2):0,(P.gas||0)*0.55);")
rep('p6.js', "case 'hide':hostNoteHide(id,20,true);break;", "case 'floorbreak':breakFloor(a.l,a.cx,a.cz,true);bcast({t:'ev',k:'floorbreak',l:a.l,cx:a.cx,cz:a.cz});break;case 'photo':photoStun(id,a);break;case 'vend':{const o=G.objById[a.id];if(o&&o.held===null){removeObj(o);bcast({t:'ev',k:'rmobj',id:o.id});}break;}\ncase 'hide':hostNoteHide(id,20,true);break;")
rep('p5.js', "    case 'peripheral':spawnGhost(d.kind,d.p,d.k,d.yaw,d.pid);break;", "    case 'peripheral':spawnGhost(d.kind,d.p,d.k,d.yaw,d.pid);break;\n    case 'floorbreak':breakFloor(d.l,d.cx,d.cz,false);break;")
# a 'floorbreak' event arrives as {t:'ev',k:'floorbreak'} through the generic event switch in p6; route it
rep('p6.js', "    case 'rattle':{const dd=G.doors[d.id];", "    case 'floorbreak':breakFloor(d.l,d.cx,d.cz,false);break;\n    case 'rattle':{const dd=G.doors[d.id];")

# ================= POLAROID =================
rep('p4.js', "  else if(d.special==='flare'){mname='vial';o.r=0.05;o.h=0.12;o.mass=0.3;o.sz=0;}", "  else if(d.special==='flare'){mname='vial';o.r=0.05;o.h=0.12;o.mass=0.3;o.sz=0;}\n  else if(d.special==='camera'){mname='camera_w';o.r=0.12;o.h=0.14;o.mass=0.8;o.sz=0;o.shots=6;o.ic='📸';o.rar=3;}")
rep('p4.js', "for(const it of map.items)spawnObj({kind:'item',tpl:it.tpl,value:it.value,x:it.x,z:it.z,k:it.k,id:it.id,yaw:it.rot});",
            "for(const it of map.items)spawnObj({kind:'item',tpl:it.tpl,value:it.value,x:it.x,z:it.z,k:it.k,id:it.id,yaw:it.rot});\n  {const rc=mulberry((map.seed||1)*13+77);const k=Math.min(map.L-1,rc()<0.6?0:1);const rooms=map.layers[k].rooms.filter(r=>r.type!=='hall'&&r.type!=='vault');if(rooms.length){const r=rooms[Math.floor(rc()*rooms.length)];const o=spawnObj({kind:'item',special:'camera',tpl:-1,value:0,x:r.cx+(rc()-0.5)*2,z:r.cz+(rc()-0.5)*2,k,id:'cam0',yaw:rc()*TAU});o.name='Polaroid';}}")
rep('p4.js', "function throwHands(power){if(!P.hands)return;const o=G.objById[P.hands];if(!o)return;", "function throwHands(power){if(!P.hands)return;const o=G.objById[P.hands];if(!o)return;if(o.special==='camera'){takePhoto(o);return;}")
rep('p4.js', "function onPickup(o){G.mission.stats.pickups++;", "function onPickup(o){G.mission.stats.pickups++;if(o.special==='camera')hintOnce('camera','The Polaroid. Left-click to shoot. The flash stuns whatever is in frame for a moment, and the company pays 500 cr for the first photo of each creature. Six shots.');")
rep('p4.js', "function setHidden(on,p){",
r"""function takePhoto(o){if(o.shotCd>G.t)return;if((o.shots||0)<=0){toast('📸 Out of film.');Aud.ui('bad');return;}o.shots--;o.shotCd=G.t+1.1;o.name='Polaroid ('+o.shots+')';updateInv();
  const fl=$('camFlash');if(fl){fl.style.transition='none';fl.style.opacity='0.95';requestAnimationFrame(()=>{fl.style.transition='opacity .45s';fl.style.opacity='0';});}
  Aud.metalClick(null,0.2,2400);setTimeout(()=>Aud.noise(0.08,0.35,null,{f:6000,type:'highpass'}),40);G.fx.shake+=0.12;emitNoise(P.pos,P.k,0.45,'flash');if(G.flash)G.fx.flashBoost=0.35;
  const data={p:[P.pos.x,P.pos.y+1.5,P.pos.z],yaw:P.yaw,pitch:P.pitch,k:P.k};if(mpHost())photoStun(P.id,data);else sendAct(Object.assign({k:'photo'},data));}
function photoStun(pid,a){const M=G.mission;if(!M)return;const px=a.p[0],py=a.p[1],pz=a.p[2];const fx=-Math.sin(a.yaw)*Math.cos(a.pitch),fy=Math.sin(a.pitch),fz=-Math.cos(a.yaw)*Math.cos(a.pitch);let hits=[];
  for(const c of G.creatures){if(c.k!==a.k||!c.visible)continue;const dx=c.pos.x-px,dy=(c.pos.y+0.8)-py,dz=c.pos.z-pz;const d=Math.hypot(dx,dy,dz);if(d>12||d<0.3)continue;if((fx*dx+fy*dy+fz*dz)/d<0.8)continue;if(!losClear(G.map,c.k,px,pz,c.pos.x,c.pos.z))continue;hits.push(c);}
  for(const c of hits){if(c.kind==='hound'){c.state='cower';c.timer=2.4;c.cowerCd=6;c.fleeFrom=new THREE.Vector3(px,py,pz);}else if(c.kind!=='warden'&&c.kind!=='swarm'&&c.kind!=='drifter'&&c.kind!=='window'){c.stunT=Math.max(c.stunT||0,2.2);}
    M.photoed=M.photoed||{};if(!M.photoed[c.kind]){M.photoed[c.kind]=true;M.photoBonus=(M.photoBonus||0)+500;const cr=CREATURES[c.kind];hostEvent(pid,{k:'toast',s:'📸 First photo of '+(cr?cr.n:c.kind)+' · +500 cr'});}}
  if(hits.length)hostEvent(pid,{k:'toast',s:'📸 '+hits.length+' in frame'});}
function setHidden(on,p){""")
rep('p1.html', '<div id="hideVig"></div>', '<div id="camFlash" style="position:fixed;inset:0;background:#fff;opacity:0;pointer-events:none;z-index:7"></div><div id="hideVig"></div>')
rep('p5.js', "c.timer-=dt;if(c.suspect!==undefined", "c.timer-=dt;if(c.stunT>0){c.stunT-=dt;c.anim='idle';if(c.rig&&c.rig.root)c.rig.root.rotation.z=Math.sin(G.t*30)*0.03;continue;}if(c.suspect!==undefined")
rep('p7.js', "const bonuses=[];if(M.objective.done){", "const bonuses=[];if(M.photoBonus)bonuses.push(['Field photography',M.photoBonus]);if(M.objective.done){")

# ================= VENDING =================
s = rd('p4.js')
i = s.find("  if(!P.downed&&!P.hidden)for(const p of G.props){if(p.n!=='locker'"); assert i > 0
j = s.find("\n", i)
ins = "\n  if(!P.downed&&!P.hidden)for(const p of G.props){if(!p.vend||p.k!==P.k)continue;consider('vend',p,new THREE.Vector3(p.x,layerY(P.k)+1.1,p.z),0.7,2.6,vendLabel());}"
if "consider('vend'" not in s: s = s[:j] + ins + s[j:]; wr('p4.js', s); print('vend consider added')
rep('p4.js', "if(t.kind==='locker'){setHidden(true,t.ref);return;}", "if(t.kind==='locker'){setHidden(true,t.ref);return;}if(t.kind==='vend'){useVend();return;}")
rep('p4.js', "function setHidden(on,p){",
r"""function vendTier(v){return v>=1500?['medkit','🩹 medkit']:v>=600?['battery','🔋 battery']:v>=250?['flare','🔥 flare']:null;}
function vendLabel(){const o=P.hands&&G.objById[P.hands];if(!o||o.kind!=='item')return 'Vending machine · hold something worth 250+ cr';if(o.special)return 'Vending machine · it does not want that';const t=vendTier(o.value||0);return t?'Feed it '+(o.name||'this')+' → '+t[1]:'Vending machine · '+(o.name||'this')+' is not worth enough (250+)';}
function useVend(){const o=P.hands&&G.objById[P.hands];if(!o||o.kind!=='item'||o.special){Aud.ui('bad');return;}const t=vendTier(o.value||0);if(!t){Aud.ui('bad');return;}P.hands=null;o.held=null;if(mpHost()){removeObj(o);if(MP.on)bcast({t:'ev',k:'rmobj',id:o.id});}else sendAct({k:'vend',id:o.id});
  if(t[0]==='medkit')P.medkits++;else if(t[0]==='battery')P.spare++;else P.flares++;updateInv();updateVitals&&updateVitals();Aud.ui('cash');Aud.metalClick(null,0.15,900);toast('🏧 '+t[1]+' dispensed. The company thanks you for your contribution.');G.mission.stats.vended=(G.mission.stats.vended||0)+1;}
function setHidden(on,p){""")
# death counters for the new sources
rep('p7.js', "fall:'Falls hurt from more than one floor.", "gas:'Green haze is gas. Coughing in it is loud and it eats your health after a few seconds. Cross fast or go around.',wire:'A live cable sparks before it bites. Watch the floor in dark corridors, and never carry fragile loot past one.',fall:'Falls hurt from more than one floor.")

r = subprocess.run([sys.executable, os.path.join(ROOT, 'build.py')], capture_output=True, text=True, encoding='utf-8', errors='replace')
print(r.stdout.strip() or r.stderr.strip())
if r.returncode: sys.exit(1)

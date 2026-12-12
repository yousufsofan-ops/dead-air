"""Hiding lockers + hold breath + creatures that saw you hide; death cam; seeded horror decals; composed music beds."""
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

# ================= HIDING =================
rep('p1.html', "#fade{", "#hideVig{display:none;position:fixed;inset:0;pointer-events:none;z-index:3;background:repeating-linear-gradient(180deg,rgba(0,0,0,.975) 0px,rgba(0,0,0,.975) 22px,rgba(0,0,0,.08) 22px,rgba(0,0,0,.08) 30px),radial-gradient(ellipse at center,transparent 30%,rgba(0,0,0,.9) 80%)}\n#hideUI{display:none;position:fixed;left:50%;bottom:120px;transform:translateX(-50%);z-index:4;text-align:center;pointer-events:none}\n#hideUI .bar{width:220px;height:8px;margin:6px auto 0;background:#1a2024;border:1px solid var(--line);border-radius:4px;overflow:hidden}\n#breathBar{height:100%;width:0;background:var(--teal);transition:width .1s}\n#hideTxt{font-size:12px;letter-spacing:.1em;color:#cfd6dc;text-shadow:0 1px 6px #000}\n#fade{")
rep('p1.html', '<div id="downed">', '<div id="hideVig"></div><div id="hideUI"><div id="hideTxt"></div><div class="bar"><div id="breathBar"></div></div></div>\n<div id="downed">')
# player state reset per mission
rep('p4.js', "P.alone=0;P.minHp=101;", "P.alone=0;P.hidden=false;P.hideSpot=null;P.killCam=null;P.breath=0;P.gaspT=0;$('hideUI').style.display='none';$('hideVig').style.display='none';P.minHp=101;")
# lockers are interactable
s = rd('p4.js')
i = s.find("const consider=(kind,ref,p,r,maxD,label)=>{"); j = s.find("\n", i)
assert i > 0
ins = "\n  if(!P.downed&&!P.hidden)for(const p of G.props){if(p.n!=='locker'||p.k!==P.k)continue;consider('locker',p,new THREE.Vector3(p.x,layerY(P.k)+1.1,p.z),0.6,2.4,'Hide in locker');}"
if "consider('locker'" not in s:
    s = s[:j] + ins + s[j:]; wr('p4.js', s); print('locker consider added')
rep('p4.js', "function interact(){if(P.dead)return;const t=lookTarget();if(!t)return;",
            "function interact(){if(P.dead)return;if(P.hidden){setHidden(false);return;}const t=lookTarget();if(!t)return;if(t.kind==='locker'){setHidden(true,t.ref);return;}")
rep('p4.js', "function emitNoise(p,k,loud,kind)",
r"""function setHidden(on,p){if(on===!!P.hidden)return;
  if(on){if(P.hands){const o=G.objById[P.hands];if(o&&o.sz>=2){toast('🚪 Too big to take in there. Drop it first.');Aud.ui('bad');return;}}
    if(mpHost())hostNoteHide(P.id,20,true);else sendAct({k:'hide'});
    P.hidden=true;P.hideSpot=p;P.hideYaw=p.rot;P.pos.set(p.x,layerY(P.k),p.z);P.vel.set(0,0,0);P.breath=0;P.gaspT=0;P.flash=false;P.crouch=false;P.sprint=false;
    Aud.door(P.pos.clone().add(new THREE.Vector3(0,1,0)),false);$('hideUI').style.display='block';$('hideVig').style.display='block';G.fx.shake+=0.15;
    hintOnce('hide','You are inside. Hold Space to hold your breath when something is close: breathing is quiet, not silent, and gasping is loud. If it saw you climb in, it knows where you are.');}
  else{P.hidden=false;const sp=P.hideSpot;P.hideSpot=null;if(sp){const fx=Math.sin(P.hideYaw),fz=Math.cos(P.hideYaw);P.pos.set(sp.x+fx*0.95,layerY(P.k),sp.z+fz*0.95);const q={x:P.pos.x,z:P.pos.z};collideCircle(G.map,P.k,q,0.35,P.pos.y,1.6);P.pos.x=q.x;P.pos.z=q.z;Aud.door(P.pos.clone().add(new THREE.Vector3(0,1,0)),false);}
    $('hideUI').style.display='none';$('hideVig').style.display='none';}}
function hideTick(dt){if(!P.hidden)return;const hold=!!(held('jump')||GP.jump);
  if(hold&&P.gaspT<=0){P.breath=Math.min(1,P.breath+dt/7);if(P.breath>=1){P.gaspT=3;P.breath=0.35;emitNoise(P.pos,P.k,0.9,'gasp');if(!Aud.play('breath_close',null,0.9))Aud.noise(0.6,0.4,null,{f:900});toast('💨 You gasped.');G.fx.shake+=0.35;if(mpHost())hostNoteHide(P.id,10,false);else sendAct({k:'gasp'});}}
  else{P.breath=Math.max(0,P.breath-dt/4);P.gaspT=Math.max(0,P.gaspT-dt);P.brT=(P.brT||0)-dt;if(P.brT<=0){P.brT=1.6;emitNoise(P.pos,P.k,0.2,'breath');}}
  const bar=$('breathBar');if(bar){bar.style.width=(P.breath*100)+'%';bar.style.background=P.breath>0.75?'var(--red)':'var(--teal)';}
  const tx=$('hideTxt');if(tx)tx.textContent=P.gaspT>0?'catching your breath…':(hold?'HOLDING BREATH':kn('interact')+' · get out    ·    hold '+kn('jump')+' · hold breath');}
function emitNoise(p,k,loud,kind)""")
# no movement / no jump while hidden; look clamped to the slits
rep('p4.js', "if(TOUCH.mx||TOUCH.my){ix+=TOUCH.mx;iz+=TOUCH.my;}", "if(TOUCH.mx||TOUCH.my){ix+=TOUCH.mx;iz+=TOUCH.my;}if(P.hidden){ix=0;iz=0;P.vel.x=0;P.vel.z=0;if(P.hideSpot){P.pos.x=P.hideSpot.x;P.pos.z=P.hideSpot.z;}}")
rep('p4.js', "const jp=!!(held('jump')||GP.jump);", "const jp=!P.hidden&&!!(held('jump')||GP.jump);")
rep('p4.js', "P.pitch=clamp(P.pitch,S.set.tp?-1.15:-1.5,S.set.tp?1.25:1.5)", "P.pitch=clamp(P.pitch,S.set.tp?-1.15:-1.5,S.set.tp?1.25:1.5);if(P.hidden){let hy=((P.yaw-P.hideYaw+Math.PI*3)%(Math.PI*2))-Math.PI;hy=clamp(hy,-0.5,0.5);P.yaw=P.hideYaw+hy;P.pitch=clamp(P.pitch,-0.45,0.45);}hideTick(dt)")
# net: hidden flag travels with the position packet
rep('p6.js', "lw:P.lookW?1:0,iv:P.inVan?1:0}", "lw:P.lookW?1:0,iv:P.inVan?1:0,hd:P.hidden?1:0}")
rep('p5.js', "a.lookW=!!d.lw;", "a.lookW=!!d.lw;a.hidden=!!d.hd;")
rep('p5.js', "r.root.visible=!a.dead;", "r.root.visible=!a.dead&&!a.hidden;")
rep('p5.js', "lookW:P.lookW,inVan:P.inVan,local:true}", "lookW:P.lookW,inVan:P.inVan,hidden:!!P.hidden,local:true}")
rep('p5.js', "lookW:a.lookW,inVan:a.inVan,local:false}", "lookW:a.lookW,inVan:a.inVan,hidden:!!a.hidden,local:false}")
rep('p6.js', "case 'grab':{const o=G.objById[a.id];", "case 'hide':hostNoteHide(id,20,true);break;case 'gasp':hostNoteHide(id,10,false);break;\ncase 'grab':{const o=G.objById[a.id];")
# creatures: hidden players are invisible unless the creature saw them go in; suspects get dragged out
rep('p5.js', "function canSee(c,pl,range){if(pl.k!==c.k||pl.dead)return false;", "function canSee(c,pl,range){if(pl.k!==c.k||pl.dead)return false;if(pl.hidden&&c.suspect!==pl.id)return false;")
rep('p5.js', "function canSee(c,pl,range){",
r"""function hostNoteHide(pid,radius,needLos){const pl=allPlayers().find(p=>p.id===pid);if(!pl)return;for(const c of G.creatures){if(c.k!==pl.k||c.pos.distanceTo(pl.pos)>radius)continue;if(DOOR_STYLE[c.kind]==='seep'||c.kind==='window'||c.kind==='hanger')continue;const aware=['chase','hunt','investigate','stalk','recoil','circle','pounce','wake'].indexOf(c.state)>=0||!needLos;if(!aware)continue;if(needLos&&!losClear(G.map,c.k,c.pos.x,c.pos.z,pl.pos.x,pl.pos.z))continue;c.suspect=pid;c.suspectT=G.t;}}
function canSee(c,pl,range){""")
rep('p5.js', "  for(const c of G.creatures.slice()){c.timer-=dt;",
            "  for(const c of G.creatures.slice()){c.timer-=dt;if(c.suspect!==undefined&&c.suspect!==null){const sp=allPlayers().find(p=>p.id===c.suspect);if(!sp||!sp.hidden||G.t-c.suspectT>25||sp.k!==c.k){c.suspect=null;}else{const d=c.pos.distanceTo(sp.pos);if(d<1.7){hostEvent(sp.id,{k:'yank'});hostDamage(sp.id,18,c.kind);c.suspect=null;c.cool=Math.max(c.cool||0,1.5);crSfx(c,c.kind,1.2);creatureAttackNoted(c);}else{moveTo(c,sp.pos.x,sp.pos.z,sp.k,(CR_CFG[c.kind]&&CR_CFG[c.kind].hunt)||3,dt);c.anim='run';c.pos.y=lerp(c.pos.y,groundY(G.map,c.k,c.pos.x,c.pos.z)+(CR_CFG[c.kind]?CR_CFG[c.kind].hover:0),dt*5);continue;}}}")
rep('p5.js', "function applyLocalEvent(ev){if(ev.k==='whisper'){", "function applyLocalEvent(ev){if(ev.k==='yank'){if(P.hidden)setHidden(false);toast('🚪 IT FOUND YOU','big');Aud.sting('scare');G.fx.shake+=1.2;G.fx.glitch=Math.max(G.fx.glitch,0.8);P.kick=1;return;}\n  if(ev.k==='whisper'){")

# ================= DEATH CAM =================
rep('p4.js', "function goDown(){if(P.downed)return;P.downed=true;P.deathSrc=P.lastHurtSrc||'unknown';",
            "function goDown(){if(P.downed)return;P.downed=true;P.deathSrc=P.lastHurtSrc||'unknown';if(P.hidden)setHidden(false);{let kc=null,kd=8;for(const c of G.creatures){if(c.k!==P.k||!c.visible)continue;const d=c.pos.distanceTo(P.pos);if(d<kd&&(c.kind===P.deathSrc||!kc)){kd=d;kc=c;}}P.killCam={t:G.t+2.6,c:kc};}")
rep('p4.js', "if(G.vm)G.vm.visible=G.vm.visible&&!S.set.tp;updateSelfAvatar(dt);",
            "if(G.vm)G.vm.visible=G.vm.visible&&!S.set.tp;updateSelfAvatar(dt);\n  /* death cam: pull back and watch it happen */if(P.killCam&&G.t<P.killCam.t&&P.downed&&!P.dead){const kc=P.killCam;const u=1-(kc.t-G.t)/2.6;const tgt=kc.c?kc.c.pos:P.pos;let dx=P.pos.x-tgt.x,dz=P.pos.z-tgt.z;let dl=Math.hypot(dx,dz);if(dl<0.2){dx=Math.sin(P.yaw);dz=Math.cos(P.yaw);dl=1;}const back=1.6+u*1.6;cam.position.set(P.pos.x+dx/dl*back,P.pos.y+0.8+u*1.7,P.pos.z+dz/dl*back);{const q={x:cam.position.x,z:cam.position.z};collideCircle(G.map,P.k,q,0.3,cam.position.y-0.3,0.6);cam.position.x=q.x;cam.position.z=q.z;}cam.lookAt(kc.c?tgt.x:P.pos.x,(kc.c?tgt.y+1.0:P.pos.y+0.4),kc.c?tgt.z:P.pos.z);if(G.vm)G.vm.visible=false;if(G.selfAv)G.selfAv.rig.root.visible=false;}")

# ================= DECALS =================
rep('p4.js', "const _signTex={};",
r"""const _decalTex={};const DECAL_PHRASES=["DON'T LOOK UP","IT HEARS YOU","THEY TAKE THE LOUD ONES","03:12","THE VAN LEFT WITHOUT US","WHISPER","NOT LOOT","GET OUT","IT ONLY MOVES WHEN YOU DON'T LOOK","WE ARE PART OF IT NOW","CLOSE THE DOORS BEHIND YOU","IT KNOWS YOUR VOICE","SHE WENT DOWN TO B3","TURN THE LIGHT OFF"];
function decalTex(kind,seed){const key=kind+':'+seed;if(_decalTex[key])return _decalTex[key];const r=mulberry(seed*131+7);const c=document.createElement('canvas');c.width=c.height=256;const x=c.getContext('2d');x.clearRect(0,0,256,256);
  const red=(a)=>'rgba('+(70+Math.floor(r()*40))+','+(6+Math.floor(r()*10))+','+(8+Math.floor(r()*8))+','+a+')';
  if(kind==='blood'){for(let i=0;i<14;i++){x.fillStyle=red(0.55+r()*0.4);x.beginPath();x.ellipse(128+(r()-0.5)*120,128+(r()-0.5)*120,20+r()*55,14+r()*40,r()*6.28,0,6.28);x.fill();}for(let i=0;i<40;i++){x.fillStyle=red(0.6+r()*0.4);x.beginPath();x.arc(r()*256,r()*256,1+r()*4,0,6.28);x.fill();}}
  else if(kind==='claw'){x.lineCap='round';for(let s=0;s<4;s++){const w=5+r()*5;x.lineWidth=w;x.strokeStyle='rgba('+(20+Math.floor(r()*30))+',12,10,'+(0.75+r()*0.25)+')';x.beginPath();const ox=40+s*48+(r()-0.5)*18;x.moveTo(ox+30,20+r()*30);x.quadraticCurveTo(ox+(r()-0.5)*30,128,ox-30,230-r()*30);x.stroke();x.lineWidth=w*0.4;x.strokeStyle=red(0.6);x.beginPath();x.moveTo(ox+28,40);x.quadraticCurveTo(ox+(r()-0.5)*20,128,ox-26,210);x.stroke();}}
  else if(kind==='hand'){x.fillStyle=red(0.8);x.beginPath();x.ellipse(128,150,46,58,0,0,6.28);x.fill();for(let f=0;f<5;f++){const a=-1.25+f*0.62;const L=f===0?55:(f===2?95:85);x.beginPath();x.ellipse(128+Math.sin(a)*(60+L*0.5),150-Math.cos(a)*(60+L*0.5)+(f===0?20:0),13,L*0.5,a,0,6.28);x.fill();}x.globalAlpha=0.45;for(let i=0;i<5;i++){x.fillRect(100+r()*60,190+i*12,8+r()*40,3);}x.globalAlpha=1;}
  else if(kind==='text'){const ph=DECAL_PHRASES[Math.floor(r()*DECAL_PHRASES.length)];x.save();x.translate(128,128);x.rotate((r()-0.5)*0.22);x.fillStyle=r()<0.5?red(0.9):'rgba(25,22,20,0.9)';x.font='bold '+(ph.length>14?30:40)+'px "Segoe Print","Comic Sans MS",cursive';x.textAlign='center';x.textBaseline='middle';const words=ph.split(' ');const lines=[];let cur='';for(const w of words){if((cur+' '+w).trim().length>13){lines.push(cur.trim());cur=w;}else cur+=' '+w;}lines.push(cur.trim());lines.forEach((l,i)=>x.fillText(l,0,(i-(lines.length-1)/2)*44));x.restore();}
  const t=new THREE.CanvasTexture(c);t.anisotropy=4;_decalTex[key]=t;return t;}
function buildDecals(map,k,lay,grp,y){try{const seed=(map.seed!==undefined?map.seed:(G.mission&&G.mission.seed!==undefined?G.mission.seed:1));const rng=mulberry(seed*7+k*7919+13);
  const mat=(kind,s)=>new THREE.MeshStandardMaterial({map:decalTex(kind,s),transparent:true,depthWrite:false,roughness:0.45,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-2});
  const addPlane=(w,h,m,x,yy,z,ry,flat)=>{const p=new THREE.Mesh(new THREE.PlaneGeometry(w,h),m);p.position.set(x,yy,z);if(flat){p.rotation.x=-Math.PI/2;p.rotation.z=ry;}else p.rotation.y=ry;p.renderOrder=3;p.userData.own=true;grp.add(p);};
  const rooms=lay.rooms.filter(r=>r.type!=='hall');if(!rooms.length)return;
  /* floor: blood pools, more as you go down */const nb=2+k+Math.floor(rng()*2);for(let i=0;i<nb;i++){const r=rooms[Math.floor(rng()*rooms.length)];const x=(r.x+0.6+rng()*(r.w-1.2))*CELL,z=(r.z+0.6+rng()*(r.h-1.2))*CELL;const sz=0.7+rng()*1.1;addPlane(sz,sz*(0.7+rng()*0.5),mat('blood',Math.floor(rng()*1e6)),x,y+0.012,z,rng()*6.28,true);}
  /* walls: claws, handprints, one scrawl per floor below the surface */const walls=lay.walls.filter(w=>!w.win&&w.len>=1);const nw=Math.min(walls.length,3+k+Math.floor(rng()*2));const nText=(k>=1||rng()<0.4)?1:0;
  for(let i=0;i<nw+nText;i++){const w=walls[Math.floor(rng()*walls.length)];const nxs=w.rot===1?[[1,0],[-1,0]]:[[0,1],[0,-1]];const ok=nxs.filter(n=>{const cx=Math.floor((w.x+n[0]*0.8)/CELL),cz=Math.floor((w.z+n[1]*0.8)/CELL);return walkable(map,k,cx,cz);});if(!ok.length)continue;const n=ok[Math.floor(rng()*ok.length)];const ry=Math.atan2(n[0],n[1]);const off=0.12+0.02;
    const kind=i>=nw?'text':(rng()<0.55?'claw':'hand');const sx=w.x+n[0]*off+(w.rot===1?0:(rng()-0.5)*Math.max(0,w.len-1.2)),sz=w.z+n[1]*off+(w.rot===1?(rng()-0.5)*Math.max(0,w.len-1.2):0);
    if(kind==='text')addPlane(1.5,1.5,mat('text',Math.floor(rng()*1e6)),sx,y+1.55,sz,ry,false);else if(kind==='claw')addPlane(0.8,0.9,mat('claw',Math.floor(rng()*1e6)),sx,y+1.35+(rng()-0.5)*0.4,sz,ry,false);else addPlane(0.5,0.55,mat('hand',Math.floor(rng()*1e6)),sx,y+1.1+(rng()-0.5)*0.4,sz,ry,false);}
  }catch(e){console.warn('decals',e);}}
const _signTex={};""")
rep('p4.js', "p.mesh=pm;G.props.push(p);}", "p.mesh=pm;G.props.push(p);}\n    buildDecals(map,k,lay,grp,y);")

# ================= MUSIC BEDS =================
rep('p2audio.js', "   m.pulseT=0;m.chordT=0;m.chord=0;}",
            "   m.pulseT=0;m.chordT=0;m.chord=0;}\n  if(!m.beds&&this.bank.music_calm){m.beds={};for(const n of ['calm','dread','hunt','collapse']){const e=this.play('music_'+n,null,0.0001,{loop:true,noVar:true,dest:this.mus});if(e)m.beds[n]=e;}}")
rep('p2audio.js', "for(let i=0;i<5;i++){const l=m.layers[i];const tv=want[i]*l.vol*",
            "if(m.beds){const dep=G.mission&&G.mission.departing;const bt={calm:(L>=0.3&&L<1)?0.5:(L>=1&&L<2?0.22:0),dread:(L>=1&&L<3)?0.5:(L>=3&&L<4?0.25:0),hunt:(L>=3&&L<6)?0.55:0,collapse:(L>=6||dep)?0.6:0};for(const n in m.beds){const g=m.beds[n].g.gain;g.value=lerp(g.value,Math.max(0.0001,bt[n]||0),dt*1.2);}}\n  for(let i=0;i<5;i++){const l=m.layers[i];const tv=want[i]*l.vol*(m.beds?0.4:1)*")

r = subprocess.run([sys.executable, os.path.join(ROOT, 'build.py')], capture_output=True, text=True, encoding='utf-8', errors='replace')
print(r.stdout.strip() or r.stderr.strip())
if r.returncode: sys.exit(1)

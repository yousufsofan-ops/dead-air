# play v310: new things to do.
#  1. Three job types: SURVIVOR (find a recruit and carry them to the van; they will not stay quiet), EVIDENCE
#     (photograph three bodies with the Polaroid), BREAKERS (the site is on red emergency lighting until you throw the
#     breaker on every floor).
#  2. The van interior works: the radio calls dispatch for a scan of the site and a crew count, the first-aid box
#     patches you up once a job, the torches on charge refill your battery.
#  3. THE OPERATOR, a monster that does nothing until it calls your radio. Answer (move, talk, key the radio, make a
#     noise) and it comes for you; give it nothing and it hangs up.
# Idempotent. Needs patch_lights300. Run from dead-air/:  python tools/patch_play310.py && python build.py
import io, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def rd(n): return io.open(os.path.join(ROOT, 'src', n), encoding='utf-8').read()
def wr(n, s): io.open(os.path.join(ROOT, 'src', n), 'w', encoding='utf-8', newline='').write(s)
def rep(s, a, b, tag):
    if b in s: return s
    assert s.count(a) == 1, (tag, s.count(a))
    return s.replace(a, b)

# ------------------------------------------------------------------ data
s = rd('p2.js')
s = rep(s, " {id:'signal',n:()=>'Shut The Signal down: four generators, in order'},",
        " {id:'survivor',n:w=>'Find '+w+' and carry them to the van'},\n {id:'evidence',n:()=>'Photograph the three bodies with the Polaroid'},\n {id:'breakers',n:()=>'Restore power: throw the breaker on every floor'},\n"
        " {id:'signal',n:()=>'Shut The Signal down: four generators, in order'},", 'objs')
s = rep(s, "const CREATURES={", "const CREATURES={\n operator:{n:'The Operator',ic:'☎',major:true,threat:3,d:'Calls your radio. Do not answer it. No walking, no talking, no radio until it hangs up.'},", 'card')
s = rep(s, "ECOSYSTEMS=[['echo','crawler'],", "ECOSYSTEMS=[['operator'],['operator','hound'],['operator','collector'],['operator','stack','drifter'],['operator','crawler'],['echo','crawler'],", 'eco')
wr('p2.js', s)

# ------------------------------------------------------------------ contracts, markers, results tips (p7)
s = rd('p7.js')
s = rep(s, "const objs=OBJECTIVES.filter(o=>o.id!=='signal'&&!(o.id==='drive'&&loc.layers<3));", "const objs=OBJECTIVES.filter(o=>o.id!=='signal'&&!(o.id==='drive'&&loc.layers<3)&&!(o.id==='breakers'&&loc.layers<2));", 'filter')
s = rep(s, "obj.value=Math.round(t.v*(loc.loot||1)*diff.mult);obj.text=od.n(t.n);}else obj.text=od.n();",
        "obj.value=Math.round(t.v*(loc.loot||1)*diff.mult);obj.text=od.n(t.n);}else if(od.id==='survivor'){obj.who='Recruit-'+(10+Math.floor(rng()*89));obj.text=od.n(obj.who);}else obj.text=od.n();", 'gen')
s = rep(s, "    case 'power':{const g=m.gen;if(!g)return null;",
        "    case 'survivor':{const sv=G.objById.survivor;return carriedOrVan(sv,o.who||'the recruit');}\n"
        "    case 'evidence':{const ev=m.specials&&m.specials.evidence;if(!ev)return null;const cam=G.objById.cam0;if(cam&&cam.held===null&&!cam.inVan)return {x:cam.p.x,z:cam.p.z,k:cam.k,label:'POLAROID',hint:'You need the Polaroid first. It is on the '+floorName(cam.k)+'.'};let best=null,bd=1e9;for(const e of ev){if(e.done)continue;const d=dist2(e.x,e.z,P.pos.x,P.pos.z)+Math.abs(e.k-P.k)*400;if(d<bd){bd=d;best=e;}}return best?{x:best.x,z:best.z,k:best.k,label:'BODY',hint:'There is a body on the '+floorName(best.k)+'. Hold the Polaroid, aim at it and left-click. '+ev.filter(e=>e.done).length+' of 3 done.'}:null;}\n"
        "    case 'breakers':{const br=m.specials&&m.specials.breakers;if(!br)return null;let best=null,bd=1e9;for(const b of br){if(b.done)continue;const d=dist2(b.x,b.z,P.pos.x,P.pos.z)+Math.abs(b.k-P.k)*400;if(d<bd){bd=d;best=b;}}return best?{x:best.x,z:best.z,k:best.k,label:'BREAKER',hint:'The breaker for the '+floorName(best.k)+'. Hold E on it. '+br.filter(b=>b.done).length+' of '+br.length+' floors have power.'}:null;}\n"
        "    case 'power':{const g=m.gen;if(!g)return null;", 'target')
s = rep(s, "const COUNTERS={", "const COUNTERS={operator:'When your radio rings, stop. Do not walk, do not talk, do not key the radio. It hangs up after eight seconds. It only keeps what it is given.',", 'counter')
wr('p7.js', s)

# ------------------------------------------------------------------ world, interaction (p4)
s = rd('p4.js')
OBJ4 = r'''/* ---- play v310: new jobs, the van's fittings ---- */
function objCount(o){const sp=G.map&&G.map.specials;const l=o.id==='evidence'?sp&&sp.evidence:o.id==='breakers'?sp&&sp.breakers:null;return l?' <span class="dim">('+l.filter(x=>x.done).length+' / '+l.length+')</span>':'';}
function evidenceDone(i){const ev=G.map.specials&&G.map.specials.evidence;if(!ev||!ev[i]||ev[i].done)return;ev[i].done=true;const n=ev.filter(e=>e.done).length;toast('Body '+n+' of '+ev.length+' photographed');Aud.ui('ok');updateObjHud();if(n>=ev.length)objectiveProgress('evidence');}
function breakerApply(i){const br=G.map.specials&&G.map.specials.breakers;if(!br||!br[i]||br[i].done)return;const b=br[i];b.done=true;for(const l of G.lights)if(l.k===b.k&&!l.eaten&&!l.dead){l.on=true;l.emerg=false;}
  const n=br.filter(x=>x.done).length;Aud.play('generator',new THREE.Vector3(b.x,layerY(b.k)+1,b.z),1);toast('POWER RESTORED · '+floorName(b.k)+' ('+n+' / '+br.length+')','big');G.fx.shake+=0.4;updateObjHud();if(n>=br.length)objectiveProgress('breakers');}
function doBreaker(b){breakerApply(b.i);emitNoise(P.pos,P.k,1.0,'machine');if(mpHost()){G.director.aggro+=0.35;if(MP.on)bcast({t:'ev',k:'brk',i:b.i});}else sendAct({k:'brk',i:b.i});}
function vanRadio(){if(G.t<(G.vanRadT||0)){toast('Dispatch: "Stand by." ('+Math.ceil(G.vanRadT-G.t)+' s)');return;}G.vanRadT=G.t+45;Aud.radioClick();Aud.radioStatic(1.6,0.25);emitNoise(P.pos,P.k,0.4,'radio');
  const M=G.mission,L=G.map.L,per=[];for(let k=0;k<L;k++)per.push(0);for(const c of G.creatures){if(c.kind==='drifter'||c.kind==='swarm')continue;per[c.k]++;}
  /* by now there are two of that voice, and only one of them has a desk */const fake=M.time>90&&Math.random()<0.18;if(fake)for(let k=0;k<L;k++)per[k]=Math.max(0,per[k]+(Math.random()<0.5?-1:1)*Math.ceil(Math.random()*2));
  const pl=allPlayers(),inV=pl.filter(p=>p.inVan&&!p.dead).length,alive=pl.filter(p=>!p.dead).length,tw=G.creatures.some(c=>c.kind==='twin');
  const scan=per.map((n,k)=>n?(k===0?'ground':'B'+k)+' ×'+n:null).filter(Boolean).join(' · ')||'nothing moving';
  setTimeout(()=>{if(G.state!=='play')return;Aud.radioClick();toast('DISPATCH · weather here: '+(fake?pick(['clear skies','dry','a lovely evening','no weather at all'],Math.random):'rain'),'big');toast('Movement: '+scan);toast('Crew: '+pl.length+' went in · '+(alive+(tw||fake?1:0))+' on my board · '+inV+' in the van');if(M.total&&!M.sandbox)toast('Van leaves in '+mmss(Math.max(0,M.total-M.time)));
    if(S.story&&S.story.s13)hintOnce('vradio','You have read page 13. Marlow always knows the weather.');},1500);}
function vanMed(){if(P.vanMed||P.hp>=100||P.downed||P.dead)return;P.vanMed=true;P.hp=Math.min(100,P.hp+40);toast('Patched up from the first-aid box. That was the only one.');Aud.sting('revive');updateInv();}
function vanCharge(){if(G.t<(P.vanChgT||0))return;P.vanChgT=G.t+120;P.batt=1;toast('Torch swapped for a charged one.');Aud.ui('ok');Aud.metalClick&&Aud.metalClick(null,0.2,1800);updateInv();}
'''
s = rep(s, "/* ---- lights v300: a light that is only a record", OBJ4 + "/* ---- lights v300: a light that is only a record", 'fn4')
# the three placements
s = rep(s, "  else if(o.id==='signal')placeSignal(map);\n}",
        "  else if(o.id==='survivor'){const sv=spawnObj({kind:'item',tpl:-1,special:'survivor',value:0,x:dr.cx+0.4,z:dr.cz-0.3,k:dr.k,id:'survivor'});sv.name=o.who||'the recruit';}\n"
        "  else if(o.id==='evidence'){const rng=mulberry((G.mission.seed^0x77)>>>0),ev=[];for(let i=0;i<3;i++){const k=Math.min(map.L-1,Math.round(i*(map.L-1)/2));const all=map.layers[k].rooms,rooms=all.filter(r=>r.type!=='hall'&&!r.safe&&!ev.some(e=>e.k===k&&e.room===r.id));const r=rooms.length?rooms[Math.floor(rng()*rooms.length)]:all[Math.floor(rng()*all.length)];const x=r.cx+(rng()-0.5)*1.6,z=r.cz+(rng()-0.5)*1.6;const c=Assets.clone('props','corpse');c.position.set(x,layerY(k),z);c.rotation.y=rng()*TAU;map.layers[k].grp.add(c);ev.push({i,x,z,k,room:r.id,done:false});}map.specials.evidence=ev;const cam=G.objById.cam0;if(cam){cam.shots=10;cam.name='Polaroid (10)';}}\n"
        "  else if(o.id==='breakers'){const rng=mulberry((G.mission.seed^0x91)>>>0),br=[],pn=Assets.g.kit&&Assets.g.kit.scene.getObjectByName('np_breaker')?'breaker':'terminal';for(let k=0;k<map.L;k++){const all=map.layers[k].rooms,rooms=all.filter(r=>r.type!=='hall'&&r.type!=='vault'&&!r.safe);const r=rooms.length?rooms[Math.floor(rng()*rooms.length)]:all[0];const x=r.cx-0.9,z=r.cz+0.9;const bm=Assets.clone('props',pn);bm.position.set(x,layerY(k),z);bm.rotation.y=Math.floor(rng()*4)*Math.PI/2;map.layers[k].grp.add(bm);map.layers[k].addCol({x0:x-0.32,x1:x+0.32,z0:z-0.32,z1:z+0.32,prop:{n:'breaker'},h:1.6});br.push({i:k,x,z,k,done:false});}map.specials.breakers=br;/* the site is on emergency lighting until you fix it */for(const l of G.lights)if(!l.dead){l.on=false;l.emerg=true;}}\n"
        "  else if(o.id==='signal')placeSignal(map);\n}", 'place')
# the survivor is a carried body
s = rep(s, "  else if(d.special==='flare'){mname='vial';", "  else if(d.special==='survivor'){mname='generic';o.r=0.45;o.h=0.5;o.mass=13;o.sz=2;o.name='the recruit';o.ic='🧍';o.rar=4;}\n  else if(d.special==='flare'){mname='vial';", 'svobj')
s = rep(s, "const m=Assets.clone(lib,mname);o.mesh=new THREE.Group();o.mesh.add(m);",
        "const m=Assets.clone(lib,mname);o.mesh=new THREE.Group();o.mesh.add(m);if(d.special==='survivor'){const rg=Assets.rig('player');if(rg){o.mesh.remove(m);applyCosmetics(rg.root,{hair:2,face:2,outfit:0,helmet:0,pack:0,acc:0,color:4});rg.play('dead',0);rg.mixer.update(0.1);o.mesh.add(rg.root);}}", 'svmesh')
# evidence: the Polaroid
s = rep(s, "  const data={p:[P.pos.x,P.pos.y+1.5,P.pos.z],yaw:P.yaw,pitch:P.pitch||0,fl:P.k};",
        "  {const ev=G.map.specials&&G.map.specials.evidence;if(ev){const pt=P.pitch||0,fx=-Math.sin(P.yaw)*Math.cos(pt),fy=Math.sin(pt),fz=-Math.cos(P.yaw)*Math.cos(pt);for(const e of ev){if(e.done||e.k!==P.k)continue;const dx=e.x-P.pos.x,dy=layerY(e.k)+0.2-(P.pos.y+1.5),dz=e.z-P.pos.z,dd=Math.hypot(dx,dy,dz);if(dd>8||dd<0.4||(fx*dx+fy*dy+fz*dz)/dd<0.7||!losClear(G.map,e.k,P.pos.x,P.pos.z,e.x,e.z))continue;evidenceDone(e.i);if(mpHost()){if(MP.on)bcast({t:'ev',k:'evid',i:e.i});}else sendAct({k:'evid',i:e.i});}}}\n"
        "  const data={p:[P.pos.x,P.pos.y+1.5,P.pos.z],yaw:P.yaw,pitch:P.pitch||0,fl:P.k};", 'photo')
# interaction points
s = rep(s, "  if(m.hatch&&P.k===0&&!G.mission.hatchUsed)consider('hatch',",
        "  {const br=m.specials&&m.specials.breakers;if(br)for(const b of br){if(b.done||b.k!==P.k)continue;consider('brk',b,new THREE.Vector3(b.x,layerY(b.k)+1.15,b.z),0.6,2.7,'Hold E · Throw the breaker');}}\n"
        "  if(P.inVan&&G.mission.state==='play'){const v=m.van;consider('vradio',v,new THREE.Vector3(v.x-0.84,1.55,v.z+0.6),0.34,3.4,G.t<(G.vanRadT||0)?'Radio · dispatch is busy':'Radio · ask dispatch for a scan');if(!P.vanMed&&P.hp<100&&!P.downed)consider('vmed',v,new THREE.Vector3(v.x+0.95,1.62,v.z+0.64),0.3,3.4,'First-aid box · patch yourself up (one use)');if(P.batt<0.97&&!(G.t<(P.vanChgT||0)))consider('vchg',v,new THREE.Vector3(v.x+1.26,2.1,v.z+0.14),0.36,3.4,'Charger · swap your torch for a full one');}\n"
        "  if(m.hatch&&P.k===0&&!G.mission.hatchUsed)consider('hatch',", 'consider')
s = rep(s, "else if(t.kind==='horn')soundHorn();", "else if(t.kind==='horn')soundHorn();else if(t.kind==='vradio')vanRadio();else if(t.kind==='vmed')vanMed();else if(t.kind==='vchg')vanCharge();", 'interact')
s = rep(s, "if(['gen','term','beac','revive','siggen','sigterm'].indexOf(t.kind)<0){P.useT=0;return;}", "if(['gen','term','beac','revive','siggen','sigterm','brk'].indexOf(t.kind)<0){P.useT=0;return;}", 'holdlist')
s = rep(s, "const need=t.kind==='gen'?6:t.kind==='term'?7:", "const need=t.kind==='brk'?4:t.kind==='gen'?6:t.kind==='term'?7:", 'need')
s = rep(s, "else if(t.kind==='siggen')doSigGen(t.ref);else if(t.kind==='sigterm')doSigTerm();}\n}", "else if(t.kind==='siggen')doSigGen(t.ref);else if(t.kind==='sigterm')doSigTerm();else if(t.kind==='brk')doBreaker(t.ref);}\n}", 'holddo')
s = rep(s, "?v=22", "?v=23", 'key')
s = rep(s, "P.fallThru=null;P.fellFloor=false;", "P.fallThru=null;P.fellFloor=false;P.vanMed=false;P.vanChgT=0;P.survNext=0;G.vanRadT=0;G.opCall=null;", 'reset')
wr('p4.js', s)

# ------------------------------------------------------------------ objectives, the Operator (p5)
s = rd('p5.js')
s = rep(s, "CR_CFG={echo:", "CR_CFG={operator:{hear:0,sight:0,speed:0,hunt:6.4,burst:99,rest:0,hover:0,r:0.45,h:2.2},echo:", 'crcfg')
s = rep(s, "  else if(o.id==='artifact'){const t=G.objById.artifact;if(t&&t.inVan)objectiveProgress('artifact');}}",
        "  else if(o.id==='artifact'){const t=G.objById.artifact;if(t&&t.inVan)objectiveProgress('artifact');}\n"
        "  else if(o.id==='survivor'){const t=G.objById.survivor;if(t){if(t.inVan)objectiveProgress('survivor');else if(t.held===P.id&&G.t>(P.survNext||0)){/* he will not stay quiet */if(P.survNext){emitNoise(P.pos,P.k,0.55,'voice');if(S.set.subs)subtitle(pick(['[he coughs]','[he is trying to say something]','[he groans]','[\"...count them again...\"]'],Math.random));Aud.tone(120+Math.random()*50,0.3,'sawtooth',0.05,null,{lp:480});}P.survNext=G.t+3.5+Math.random()*4.5;}}}}", 'check')
s = rep(s, "$('objMain').innerHTML=(o.done?'':'▸ ')+o.text+(o.id==='quota'?' <span class=\"dim\">('+fmt(vanValue())+' / '+fmt(o.quota)+')</span>':'');",
        "$('objMain').innerHTML=(o.done?'':'▸ ')+o.text+(o.id==='quota'?' <span class=\"dim\">('+fmt(vanValue())+' / '+fmt(o.quota)+')</span>':objCount(o));", 'hud')
# the Operator
s = rep(s, "function spawnEco(kind,k,rp,rng){",
        "/* ---- THE OPERATOR: it calls. Whoever it calls must give it nothing. ---- */\n"
        "function opCell(p,far){for(let i=0;i<50;i++){const c=randomWalkCell(G.map,p.k);const d=dist2(c.x,c.z,p.pos.x,p.pos.z);if(far?d>26:(d>7&&d<16&&(i>30||losClear(G.map,p.k,p.pos.x,p.pos.z,c.x,c.z))))return c;}return null;}\n"
        "function opMove(c,cell){if(!cell)return;c.pos.set(cell.x,groundY(G.map,cell.k,cell.x,cell.z),cell.z);c.k=cell.k;c.path=null;}\n"
        "function spawnEco(kind,k,rp,rng){", 'opfn')
s = rep(s, "    switch(c.kind){\n    case 'echo':{",
        "    switch(c.kind){\n"
        "    case 'operator':{\n"
        "      const tgt=()=>allPlayers().find(p=>p.id===c.target);\n"
        "      if(c.state==='wander'||c.state==='wait'){c.state='wait';c.anim='idle';if(c.cool<=0){const n=nearestPlayer(c,p=>!p.inVan&&!p.downed);if(n){opMove(c,opCell(n.p,false));c.target=n.p.id;c.state='stand';c.timer=2.6;}else c.cool=6;}}\n"
        "      else if(c.state==='stand'){c.anim='idle';const pl=tgt();if(pl)c.yaw=Math.atan2(pl.pos.x-c.pos.x,pl.pos.z-c.pos.z);if(c.timer<=0){if(pl&&!pl.dead&&!pl.inVan&&pl.k===c.k&&c.pos.distanceTo(pl.pos)<30){c.state='call';c.timer=8;c.grace=G.t+1.7;hostEvent(pl.id,{k:'opcall',t:8});crSfx(c,'ring',1);}else{c.state='wait';c.cool=8;}}}\n"
        "      else if(c.state==='call'){c.anim='idle';const pl=tgt();if(!pl||pl.dead||pl.inVan||pl.k!==c.k){if(pl)hostEvent(pl.id,{k:'opend',a:0});c.state='wait';c.cool=20;opMove(c,pl?opCell(pl,true):null);break;}\n"
        "        c.yaw=Math.atan2(pl.pos.x-c.pos.x,pl.pos.z-c.pos.z);let ans=false;\n"
        "        if(G.t>c.grace){if(pl.speed>1.1)ans=true;const av=G.avatars[pl.id];if(pl.local?(P.radio.on||P.talk):!!(av&&(av.talk||av.radio)))ans=true;for(const n of NOISES)if(n.pid===pl.id&&n.t>c.grace&&n.loud>=0.25)ans=true;}\n"
        "        if(ans){c.state='hunt';c.timer=9;hostEvent(pl.id,{k:'opend',a:1});creatureAttackNoted(c);G.director.aggro+=0.3;}\n"
        "        else if(c.timer<=0){hostEvent(pl.id,{k:'opend',a:0});c.state='wait';c.cool=34+Math.random()*20;c.goT=G.t+2.2;}}\n"
        "      else if(c.state==='hunt'){c.anim='run';const pl=tgt();if(!pl||pl.dead||pl.inVan||c.timer<=0){c.state='wait';c.cool=26;c.goT=G.t+0.8;break;}\n"
        "        moveTo(c,pl.pos.x,pl.pos.z,pl.k,hunt,dt);if(pl.k===c.k&&c.pos.distanceTo(pl.pos)<reach('operator')){hostDamage(pl.id,32,'operator');hostEvent(pl.id,{k:'opjam'});crSfx(c,'scream',1.2);c.state='wait';c.cool=32;c.goT=G.t+0.7;}}\n"
        "      if(c.goT&&G.t>c.goT&&c.state==='wait'){c.goT=0;const n=nearestPlayer(c,p=>!p.dead);if(n)opMove(c,opCell(n.p,true));}\n"
        "      break;}\n"
        "    case 'echo':{", 'opai')
s = rep(s, "  initHeadTrack(c);c.rig.play(kind==='drifter'?'float':'idle',0);",
        "  if(kind==='operator'){c.state='wait';c.cool=14+Math.random()*12;c.lampM=[];try{const om=Assets.clone('kit','nc_operator');c.rig.root.add(om);om.traverse(q=>{if(q.isMesh&&q.material&&q.material.name==='kx_op_lamp_light'){q.material=q.material.clone();c.lampM.push(q.material);}});}catch(e){}}\n"
        "  initHeadTrack(c);c.rig.play(kind==='drifter'?'float':'idle',0);", 'opspawn')
s = rep(s, "  if(c.kind==='lighteater')r.root.rotation.z=Math.sin(G.t*0.8)*0.08;",
        "  if(c.kind==='lighteater')r.root.rotation.z=Math.sin(G.t*0.8)*0.08;\n"
        "  if(c.kind==='operator'){const st=c.state,on=st==='call'?(Math.sin(G.t*20)>0?3.2:0.2):st==='hunt'?3.2:0.25;if(c.lampM)for(const lm of c.lampM)lm.emissiveIntensity=on;if(st==='hunt'){/* it does not walk. It is transmitted. */r.root.position.x+=(Math.random()-0.5)*0.09;r.root.position.z+=(Math.random()-0.5)*0.09;r.root.rotation.z=(Math.random()-0.5)*0.1;r.root.visible=c.visible&&Math.random()>0.16;}else if(st==='call')r.root.rotation.z=Math.sin(G.t*1.3)*0.025;}", 'opvis')
s = rep(s, "function applyLocalEvent(ev){",
        "function applyLocalEvent(ev){\n"
        "  if(ev.k==='opcall'){G.opCall={until:G.t+ev.t};Aud.radioClick();Aud.radioStatic(ev.t,0.2);Aud.creature('ring',null,0.9);$('radio').classList.add('rx');if(VOICE.clips&&VOICE.clips.length)setTimeout(()=>{if(G.opCall)echoPlayClip(null,true,0.8);},2200);subtitle('[your radio] \"...are you there?\"');if(!hintOnce('operator','YOUR RADIO IS RINGING. Do not answer it: stand still, no talking, no radio, until it stops. It only keeps what it is given.'))toast('IT IS CALLING. GIVE IT NOTHING.','big');return;}\n"
        "  if(ev.k==='opend'){G.opCall=null;$('radio').classList.remove('rx');if(ev.a){toast('YOU ANSWERED.','big');Aud.sting('scare');G.fx.glitch=Math.max(G.fx.glitch,0.9);G.fx.shake+=1;}else{subtitle('[it hung up]');Aud.radioClick();}return;}\n"
        "  if(ev.k==='opjam'){P.radio.on=false;P.radio.batt=0;G.fx.glitch=1.2;G.fx.shake+=2;toast('It has your voice now. Your radio is dead.','big');return;}", 'opev')
wr('p5.js', s)

# ------------------------------------------------------------------ co-op (p6)
s = rd('p6.js')
s = rep(s, "    case 'hatch':G.map.hatch.found=true;bcast({t:'ev',k:'hatch'});break;",
        "    case 'brk':breakerApply(a.i);G.director.aggro+=0.35;bcast({t:'ev',k:'brk',i:a.i});break;\n    case 'evid':evidenceDone(a.i);bcast({t:'ev',k:'evid',i:a.i});break;\n"
        "    case 'hatch':G.map.hatch.found=true;bcast({t:'ev',k:'hatch'});break;", 'hostact')
s = rep(s, "    case 'hatch':G.map.hatch.found=true;toast('Emergency hatch located (see map)');break;",
        "    case 'brk':breakerApply(d.i);break;\n    case 'evid':evidenceDone(d.i);break;\n"
        "    case 'hatch':G.map.hatch.found=true;toast('Emergency hatch located (see map)');break;", 'clientev')
wr('p6.js', s)
print('patched')

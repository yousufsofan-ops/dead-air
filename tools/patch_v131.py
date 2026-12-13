# v131: dust motes shader, mic that actually opens, vaults can no longer seal off stairs, Guide setting,
# cosmetics whose mesh names carry a 001 suffix show again, new player model cache key. Idempotent.
import re, os, subprocess, sys
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
def rd(n): return open(os.path.join(D, 'src', n), encoding='utf-8').read()
def wr(n, s): open(os.path.join(D, 'src', n), 'w', encoding='utf-8', newline='').write(s)
def rep(s, a, b, tag):
    if b in s: return s
    assert s.count(a) == 1, '%s: anchor found %d times' % (tag, s.count(a))
    return s.replace(a, b)

# ------------------------------------------------------------------ p5: cosmetics name test
s = rd('p5.js')
s = rep(s, r"const n=(m.name||'').replace(/_\d+$/,'');", r"const n=(m.name||'').replace(/_\d+$/,'').replace(/\d{3}$/,'');", 'cos')
wr('p5.js', s)

# ------------------------------------------------------------------ p4: model cache key + dust
s = rd('p4.js')
s = s.replace("'?v=12'", "'?v=13'")
DUST = r'''/* dust motes: soft round specks that hang in the world, drift and tumble, and light up inside the flashlight beam */
  {const n=S.set.gfx>=2?1500:750,pos=new Float32Array(n*3),rnd=new Float32Array(n*3);for(let i=0;i<n;i++){pos[i*3]=Math.random()*10;pos[i*3+1]=Math.random()*4;pos[i*3+2]=Math.random()*10;rnd[i*3]=Math.random();rnd[i*3+1]=Math.random();rnd[i*3+2]=Math.random();}
   const dg=new THREE.BufferGeometry();dg.setAttribute('position',new THREE.BufferAttribute(pos,3));dg.setAttribute('aRnd',new THREE.BufferAttribute(rnd,3));
   G.dustU={uT:{value:0},uCam:{value:new THREE.Vector3()},uDir:{value:new THREE.Vector3(0,0,-1)},uBeam:{value:0},uPx:{value:600},uCol:{value:new THREE.Color(pal.light).lerp(new THREE.Color(0xe6dcc6),0.65)}};
   G.dust=new THREE.Points(dg,new THREE.ShaderMaterial({uniforms:G.dustU,transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,
    vertexShader:'attribute vec3 aRnd;uniform float uT,uBeam,uPx;uniform vec3 uCam,uDir;varying float vA;void main(){vec3 box=vec3(10.,4.,10.);vec3 p=position;p.y-=uT*(0.010+aRnd.x*0.018);p.x+=sin(uT*(0.11+aRnd.y*0.13)+aRnd.z*40.)*0.35+uT*0.012;p.z+=cos(uT*(0.09+aRnd.x*0.12)+aRnd.y*40.)*0.35;p=mod(p-uCam+box*0.5,box)-box*0.5+uCam;vec4 mv=modelViewMatrix*vec4(p,1.);float d=-mv.z;float cone=smoothstep(0.86,0.985,dot(normalize(p-uCam),uDir))*uBeam;float size=(0.011+aRnd.z*aRnd.z*0.03)*(1.+cone*0.5);gl_PointSize=clamp(size*uPx/max(d,0.2),1.,22.);float tw=0.65+0.35*sin(uT*(0.5+aRnd.y*1.6)+aRnd.x*30.);vA=(0.14+0.6*cone)*smoothstep(0.25,0.9,d)*(1.-smoothstep(3.2,5.,d))*tw;gl_Position=projectionMatrix*mv;}',
    fragmentShader:'uniform vec3 uCol;varying float vA;void main(){vec2 c=gl_PointCoord-0.5;float r=dot(c,c)*4.;float a=exp(-r*3.2)*(1.-smoothstep(0.75,1.,r));gl_FragColor=vec4(uCol,vA*a);}'}));G.dust.frustumCulled=false;sc.add(G.dust);}'''
if 'G.dustU' not in s:
    s, k = re.subn(r"/\* dust motes \*/\n  \{const n=400.*?sc\.add\(G\.dust\);\}", lambda m: DUST, s)
    assert k == 1, 'dust block'
wr('p4.js', s)

# ------------------------------------------------------------------ p3: a locked vault must be a dead end
s = rd('p3.js')
VAULT = r'''  /* ---- 6c. a locked vault must be a dead end. If sealing every vault door cuts off another room or a stair end, the vault in the way stops being one ---- */
  for(let pass=0;pass<8;pass++){const locked=map.doors.filter(d=>d.locked&&d.cells&&!d.blast);if(!locked.length)break;const added=[];
    for(const d of locked){const lay=map.layers[d.k];const key=edgeKey(d.cells[0][0],d.cells[0][1],d.cells[1][0],d.cells[1][1]);if(!lay.blocked.has(key)){lay.blocked.add(key);added.push([lay,key]);}}
    const reach=reachFrom(map,0,map.spawn.x,map.spawn.z);for(const a of added)a[0].blocked.delete(a[1]);
    const isV=(lay,c)=>{const r=lay.room[idx(c[0],c[1])];return r>=0&&lay.rooms[r]&&lay.rooms[r].type==='vault'?lay.rooms[r]:null;};
    let cut=false;for(let k=0;k<L&&!cut;k++){const lay=map.layers[k];for(const r of lay.rooms)if(r.type!=='vault'&&!reach.has(k*W*H+idx(r.x,r.z))){cut=true;break;}for(const e of lay.ends)if(inb(e[0],e[1])&&!reach.has(k*W*H+idx(e[0],e[1]))){cut=true;break;}}
    if(!cut)break;
    const seen=new Map();for(const d of locked){const lay=map.layers[d.k];for(let i=0;i<2;i++){const v=isV(lay,d.cells[i]);if(!v)continue;const out=d.cells[1-i];const st=seen.get(v)||{in:0,out:0,ends:0};if(reach.has(d.k*W*H+idx(out[0],out[1])))st.in++;else st.out++;seen.set(v,st);}}
    let demoted=0;const demote=v=>{v.type='storage';demoted++;for(const d of locked){const lay=map.layers[d.k];if(isV(lay,d.cells[0])===null&&isV(lay,d.cells[1])===null){d.locked=false;d.red=false;}}};
    for(const [v,st] of seen)if(st.in&&st.out)demote(v);
    if(!demoted)for(const [v] of seen)demote(v);   /* a stair end inside the vault itself, or a chain: open them all rather than strand anyone */
    if(!demoted)break;}
'''
if '6c. a locked vault' not in s:
    a = "  /* ---- 7. vents, lights, props, loot, docs ---- */"
    assert s.count(a) == 1; s = s.replace(a, VAULT + a)
wr('p3.js', s)

# ------------------------------------------------------------------ p6: voice
s = rd('p6.js')
s = rep(s, "catch(e){VOICE.err=(e&&e.name==='NotAllowedError')?'Microphone blocked — allow it in the address bar.':'No microphone found.';renderCrew();return;}",
        "catch(e){const nm=e&&e.name;VOICE.err=nm==='NotAllowedError'?'Microphone blocked. Click the lock/mic icon in the address bar and allow it.':nm==='NotFoundError'?'No microphone found. Plug one in or pick one in Windows sound settings.':nm==='NotReadableError'?'Microphone is busy or blocked by Windows privacy settings (Settings > Privacy > Microphone).':'Could not open the microphone ('+(nm||'error')+').';toast('🎙 '+VOICE.err,'big');renderCrew();updateMicHud();return;}", 'gum')
s = rep(s, "VOICE.src=c.createMediaStreamSource(VOICE.stream);VOICE.an=analyserFor(VOICE.src);captureFrom(VOICE.src,'me');",
        "VOICE.src=c.createMediaStreamSource(VOICE.stream);VOICE.an=analyserFor(VOICE.src);voiceOut();VOICE.src.connect(VOICE.txG);captureFrom(VOICE.src,'me');", 'src')
s = rep(s, "VOICE.calls={};VOICE.remotes={};VOICE.stream=null;VOICE.on=false;VOICE.an=null;VOICE.src=null;updateMicHud();}",
        "VOICE.calls={};VOICE.remotes={};if(VOICE.src){try{VOICE.src.disconnect();}catch(e){}}if(VOICE.txG)VOICE.txG.gain.value=0;VOICE.stream=null;VOICE.on=false;VOICE.an=null;VOICE.src=null;VOICE.lvl=0;micMeter();updateMicHud();}", 'stop')
s = rep(s, "function setTx(on){if(!VOICE.stream)return;const en=on&&!VOICE.muted;VOICE.stream.getAudioTracks().forEach(t=>{if(t.enabled!==en)t.enabled=en;});}",
        "/* outgoing voice: mic -> gate gain -> ONE stream that every call sends. The gate is the gain, never the mic track, so the level meter (and voice activation) always hears the raw mic. The stream exists before the mic does, so a player who enables voice late is heard over the calls already open. */\n"
        "function voiceOut(){const c=Aud.init();if(!VOICE.out){VOICE.out=c.createMediaStreamDestination();VOICE.txG=c.createGain();VOICE.txG.gain.value=0;VOICE.txG.connect(VOICE.out);}return VOICE.out.stream;}\n"
        "function setTx(on){if(!VOICE.txG)return;const en=!!(on&&VOICE.on&&!VOICE.muted);if(VOICE.txOn===en)return;VOICE.txOn=en;const g=VOICE.txG.gain,t=Aud.ctx.currentTime;g.cancelScheduledValues(t);g.setTargetAtTime(en?1:0,t,0.012);}\n"
        "function micMeter(){const w=VOICE.on&&!VOICE.muted?Math.round(Math.min(1,VOICE.lvl*4)*96):0;if(w===VOICE._mw)return;VOICE._mw=w;const sh=w?'inset '+w+'px 0 0 rgba(125,220,125,.3)':'';for(const id of ['micI','hubMic']){const el=$(id);if(el)el.style.boxShadow=sh;}}", 'settx')
s = rep(s, "function voiceDropPeer(pk){const r=VOICE.remotes[pk];if(!r)return;try{r.el.pause();r.el.srcObject=null;r.el.remove();r.src.disconnect();}catch(e){}delete VOICE.remotes[pk];if(VOICE.calls[pk]){try{VOICE.calls[pk].close();}catch(e){}delete VOICE.calls[pk];}}",
        "function voiceDropAudio(pk){const r=VOICE.remotes[pk];if(!r)return;try{r.el.pause();r.el.srcObject=null;r.el.remove();r.src.disconnect();}catch(e){}delete VOICE.remotes[pk];}\n"
        "function voiceDropPeer(pk){voiceDropAudio(pk);if(VOICE.calls[pk]){try{VOICE.calls[pk].close();}catch(e){}delete VOICE.calls[pk];}}", 'drop')
s = rep(s, "function attachRemote(pk,stream){voiceDropPeer(pk);const c=Aud.init();", "function attachRemote(pk,stream){voiceDropAudio(pk);const c=Aud.init();", 'attach')
s = rep(s, "try{const call=MP.peer.call(pk,VOICE.stream);if(!call)return;VOICE.calls[pk]=call;call.on('stream',s=>attachRemote(pk,s));call.on('close',()=>{delete VOICE.calls[pk];});call.on('error',()=>{});}catch(e){}}",
        "try{const call=MP.peer.call(pk,voiceOut());if(!call)return;VOICE.calls[pk]=call;call.on('stream',s=>attachRemote(pk,s));call.on('close',()=>{if(VOICE.calls[pk]===call)delete VOICE.calls[pk];});call.on('error',()=>{});}catch(e){}}", 'call')
s = rep(s, "try{call.answer(VOICE.stream||undefined);VOICE.calls[call.peer]=call;call.on('stream',s=>attachRemote(call.peer,s));call.on('close',()=>{delete VOICE.calls[call.peer];});call.on('error',()=>{});}catch(e){}});}",
        "try{call.answer(voiceOut());VOICE.calls[call.peer]=call;call.on('stream',s=>attachRemote(call.peer,s));call.on('close',()=>{if(VOICE.calls[call.peer]===call)delete VOICE.calls[call.peer];});call.on('error',()=>{});}catch(e){}});}", 'answer')
s = rep(s, "function voiceLobbyTick(dt){if(!VOICE.on)return;VOICE.lvl=VOICE.muted?0:anLevel(VOICE.an);P.micLvl=VOICE.lvl;",
        "function voiceLobbyTick(dt){if(!VOICE.on)return;VOICE.lvl=VOICE.muted?0:anLevel(VOICE.an);P.micLvl=VOICE.lvl;micMeter();", 'lobbytick')
s = rep(s, "/* local TX gating */VOICE.lvl=VOICE.muted?0:anLevel(VOICE.an);P.micLvl=VOICE.lvl;", "/* local TX gating */VOICE.lvl=VOICE.muted?0:anLevel(VOICE.an);P.micLvl=VOICE.lvl;micMeter();", 'tick')
wr('p6.js', s)

# ------------------------------------------------------------------ p2 / p1 / p7: Guide setting
s = rd('p2.js')
s = rep(s, "if(S.set.voiceAuto===undefined)S.set.voiceAuto=true;", "if(S.set.voiceAuto===undefined)S.set.voiceAuto=true;if(S.set.guide===undefined)S.set.guide=true;", 'guide default')
wr('p2.js', s)
s = rd('p1.html')
s = rep(s, '<div id="objHint" class="dim" style="font-size:11px;margin:2px 0 4px;color:#ffd27a"></div>', '<div id="objHint" class="dim" style="font-size:11px;margin:2px 0 4px;color:#ffd27a"></div><div id="guide"></div>', 'guide el')
if '#guide{' not in s:
    a = "#compass{position:absolute;"
    assert s.count(a) == 1
    s = s.replace(a, "#guide{display:none;margin:6px 0 4px;padding:6px 0 0;border-top:1px solid rgba(255,210,122,.35);font-size:12.5px;line-height:1.45;color:#eee}\n#guide b{color:#ffd27a;letter-spacing:.05em}\n#guide i{display:block;font-style:normal;font-size:11px;color:var(--dim);margin-top:2px}\n" + a)
wr('p1.html', s)
s = rd('p7.js')
s = rep(s, "const SETTINGS=[['Mouse sensitivity','sens','range',0.1,1.5,0.05],", "const SETTINGS=[['Guide: always show what to do next and where to go','guide','toggle'],['Mouse sensitivity','sens','range',0.1,1.5,0.05],", 'guide row')
s = rep(s, "const show=G.objMarkT>G.t&&t&&!t.nomark&&!P.dead;if(!_objMark){", "const gd=!!S.set.guide&&G.state==='play';if(gd&&G.objMarkT<G.t+1.2)G.objMarkT=G.t+1.2;guideTick(t,gd);if(hint){const hd=gd?'none':'';if(hint.style.display!==hd)hint.style.display=hd;}const show=G.objMarkT>G.t&&t&&!t.nomark&&!P.dead;if(!_objMark){", 'guide hook')
s = rep(s, "if(!G._objSub||G.t-G._objSub>0.5){G._objSub=G.t;subtitle(", "if(!gd&&(!G._objSub||G.t-G._objSub>0.5)){G._objSub=G.t;subtitle(", 'guide sub')
GUIDE = r'''/* ---------- Guide (Settings > Guide): one line that always says what to do right now, and the marker never fades ---------- */
function guideStep(t){const M=G.mission;if(!M||!G.map)return null;const E=kn('interact');
  if(P.dead)return ['💀','You are dead. Your crew can still get out. You ride home either way.'];
  if(P.downed)return ['🩸','You are down. A teammate has to hold '+E+' on you to get you back up.'];
  if(P.hidden)return ['🚪','You are hidden. Hold '+kn('jump')+' to hold your breath. Press '+E+' to step out once it goes quiet.'];
  if(M.departing)return ['🚐',P.inVan?'Stay inside. The van is leaving.':'THE VAN IS LEAVING. Get inside it now.'];
  if((G.creatures||[]).some(c=>c.k===P.k&&c.pos&&(c.state==='hunt'||c.state==='attack')&&dist2(c.pos.x,c.pos.z,P.pos.x,P.pos.z)<16))return ['⚠','Something is hunting on this floor. Crouch ('+kn('crouch')+'), light off ('+kn('flashlight')+'), break line of sight, or hide in a locker ('+E+').'];
  if(P.hp<45&&P.medkits>0)return ['🩹','You are hurt. Press '+kn('medkit')+' to use a medkit.'];
  if(P.flash&&P.batt<0.15&&P.spare>0)return ['🔋','Your light is dying. Press '+kn('battery')+' to swap in a spare battery.'];
  if(P.inVan&&(P.hands||P.pockets.length))return ['📦','Drop your loot here ('+kn('drop')+'). It only counts once it is inside the van.'];
  if(M.objective&&M.objective.done&&P.inVan&&!vanLocked())return ['🚐',(!MP.on||mpHost())?'Job done. Look toward the front of the van until DEPART shows, then press '+E+'. Or go back in for more loot.':'Job done. Stay in the van; the host starts it.'];
  if(vanLocked()&&P.inVan)return ['⏳','The van stays sealed for the first minute. Head inside the building and start looting.'];
  return null;}
function guideTick(t,on){const el=$('guide');if(!el)return;if(!on||G.paused){if(el.style.display!=='none')el.style.display='none';return;}
  if(G._gdT&&G.t-G._gdT<0.25)return;G._gdT=G.t;const st=guideStep(t);let where='';
  if(t&&!t.nomark&&!P.dead){const d=Math.round(Math.hypot(t.x-P.pos.x,t.z-P.pos.z)),fl=t.k-P.k;where=t.label+' · '+d+'m'+(fl?' · '+Math.abs(fl)+' floor'+(Math.abs(fl)>1?'s':'')+(fl>0?' down':' up'):'');}
  const esc=x=>String(x).replace(/&/g,'&amp;').replace(/</g,'&lt;');
  const h=st?'<b>'+st[0]+' NOW</b> '+esc(st[1])+(where?'<i>then: '+esc(where)+' (follow the ◎ marker)</i>':''):(t?'<b>▶ '+esc(where||t.label)+'</b><br>'+esc(t.hint||'')+'<i>Follow the ◎ marker. '+kn('objective')+' switches it between the objective and the stairs.</i>':'');
  if(h!==G._gdH){G._gdH=h;el.innerHTML=h;}const disp=h?'block':'none';if(el.style.display!==disp)el.style.display=disp;}
'''
if 'function guideStep' not in s:
    a = "function showObjMarker(sec){"
    assert s.count(a) == 1; s = s.replace(a, GUIDE + a)
s = rep(s, "if(G.dust){G.dust.position.set(P.pos.x,P.pos.y,P.pos.z);G.dust.rotation.y+=dt*0.02;}",
        "if(G.dust&&G.dustU){const u=G.dustU;u.uT.value=G.t;u.uCam.value.copy(G.cam.position);G.cam.getWorldDirection(u.uDir.value);u.uBeam.value=lerp(u.uBeam.value,(P.flash&&P.batt>0)?1:0,0.2);u.uPx.value=G.ren.domElement.height/(2*Math.tan(G.cam.fov*Math.PI/360));}", 'dust tick')
wr('p7.js', s)
print(subprocess.run([sys.executable, 'build.py'], cwd=D, capture_output=True, text=True, encoding='utf-8', errors='replace').stdout[-600:])

# ------------------------------------------------------------------ v131b: a staircase nobody can reach is a generation failure, and the marker never points at one
s = rd('p3.js')
s = rep(s, "for(let k=0;k<L;k++)for(const r of map.layers[k].rooms){if(!reach.has(k*W*H+idx(r.x,r.z)))un++;}",
        "for(let k=0;k<L;k++){for(const r of map.layers[k].rooms){if(!reach.has(k*W*H+idx(r.x,r.z)))un++;}for(const e of map.layers[k].ends){if(inb(e[0],e[1])&&!reach.has(k*W*H+idx(e[0],e[1])))un++;}}\n    for(const st of map.stairs){const ux=st.x-st.dx,uz=st.z-st.dz,lx=st.x+st.dx*3,lz=st.z+st.dz*3;st.dead=!inb(ux,uz)||!inb(lx,lz)||!reach.has(st.k*W*H+idx(ux,uz))||!reach.has((st.k+1)*W*H+idx(lx,lz));}", 'final check')
wr('p3.js', s)
s = rd('p7.js')
s = rep(s, "for(const st of G.map.stairs){let ex,ez;if(up){", "for(const st of G.map.stairs){if(st.dead)continue;let ex,ez;if(up){", 'dead stairs')
wr('p7.js', s)
print(subprocess.run([sys.executable, 'build.py'], cwd=D, capture_output=True, text=True, encoding='utf-8', errors='replace').stdout[-200:])

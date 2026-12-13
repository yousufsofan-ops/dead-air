# House scene fix: leftover mission state no longer bleeds into the ride home, and the house gets a real roof,
# gables, porch, window frames, door frames, trim, curtains and room detail.
import subprocess, sys, os
os.chdir(os.path.join(os.path.dirname(__file__), '..'))
def rd(f): return open('src/' + f, encoding='utf-8').read()
def wr(f, s): open('src/' + f, 'w', encoding='utf-8').write(s)
def rep(fn, a, b, s):
    if b in s: return s
    assert a in s, (fn, a[:70]); return s.replace(a, b, 1)

s = rd('p7.js')
# ---- 1. playHome: drop everything the site left on the player ----
a = "function playHome(r,next){G.state='home';G.paused=false;document.exitPointerLock();$('hud').classList.remove('on');document.body.style.filter='';"
b = ("function playHome(r,next){G.state='home';G.paused=false;document.exitPointerLock();$('hud').classList.remove('on');document.body.style.filter='';"
     "P.hidden=false;P.hideSpot=null;P.gas=0;P.gasHurtT=0;P.killCam=null;P.breath=0;P.gaspT=0;P.kick=0;G.fx.danger=0;G.fx.shake=0;G.fx.glitch=0;G.fx.blind=0;G.fx.lightsOut=0;G.fx.flicker=0;G.fx.flashBoost=0;"
     "for(const id of ['hideUI','hideVig','downed','keyBar','camFlash'])if($(id)){$(id).style.display='none';if(id==='camFlash')$(id).style.opacity='0';}if($('floats'))$('floats').innerHTML='';if($('subs'))$('subs').textContent='';if(G.mission){G.mission.vo30=true;G.mission.voNow=true;}")
s = rep('p7', a, b, s)

# ---- 2. roof: slabs that meet at a ridge, ridge cap, gable walls, fascia ----
a = "const roofM=M(0x2b2326);const r1=box(5.4,0.35,8,roofM,-3.35,5.2,-7);r1.rotation.z=0.62;const r2=box(5.4,0.35,8,roofM,1.35,5.2,-7);r2.rotation.z=-0.62;box(0.9,1.6,0.9,M(0x4a3b36),1.6,5.6,-8.5);"
b = ("const roofM=M(0x2b2326,{map:mkTex('tiles','#2b2326')});const RA=Math.atan2(2.8,4.9),RL=Math.hypot(2.8,4.9)+0.7;"
     "const r1=box(RL,0.22,8.6,roofM,-3.45-0.3*Math.cos(RA),5.5+0.3*Math.sin(RA)-0.2,-7);r1.rotation.z=RA;const r2=box(RL,0.22,8.6,roofM,1.45+0.3*Math.cos(RA),5.5+0.3*Math.sin(RA)-0.2,-7);r2.rotation.z=-RA;"
     "box(0.5,0.18,8.7,M(0x1d1719),-1,6.98,-7);/* ridge cap */"
     "{const g=new THREE.Shape();g.moveTo(-5.75,4.19);g.lineTo(3.75,4.19);g.lineTo(-1,6.9);g.lineTo(-5.75,4.19);const geo=new THREE.ExtrudeGeometry(g,{depth:0.26,bevelEnabled:false});for(const z of [-3.76,-10.5]){const m=new THREE.Mesh(geo,wallM);m.position.set(0,0,z);m.castShadow=m.receiveShadow=true;sc.add(m);}}"
     "box(0.5,0.4,0.06,M(0x15110f),-1,5.0,-3.47);for(let i=0;i<4;i++)box(0.5,0.03,0.08,trimM,-1,4.85+i*0.1,-3.45);/* attic vent */"
     "for(const x of [-5.95,3.95])box(0.1,0.3,8.7,trimM,x,4.0,-7);/* fascia */"
     "box(0.9,1.6,0.9,M(0x4a3b36,{map:mkTex('brick','#4a3b36')}),1.6,6.2,-8.5);box(1.0,0.12,1.0,M(0x222),1.6,7.05,-8.5);")
s = rep('p7', a, b, s)

# ---- 3. windows: real frames with a mullion cross, curtains inside ----
a = "for(const w of [w1,w2]){box(1.5,1.4,0.1,trimM,w.position.x,w.position.y,-3.66);box(1.5,1.4,0.1,trimM,w.position.x,w.position.y,-3.34);}"
b = ("const frame=(x,y,z,w,h)=>{const t=0.08,d=0.36;box(w+2*t,t,d,trimM,x,y+h/2+t/2,z);box(w+2*t,t,d,trimM,x,y-h/2-t/2,z);box(t,h,d,trimM,x-w/2-t/2,y,z);box(t,h,d,trimM,x+w/2+t/2,y,z);box(0.05,h,0.3,trimM,x,y,z);box(w,0.05,0.3,trimM,x,y,z);box(w+0.4,0.08,0.5,trimM,x,y-h/2-0.1,z);};"
     "for(const w of [w1,w2]){frame(w.position.x,w.position.y,-3.5,1.3,1.2);const cm=M(w===w1?0x6b2a2a:0x2f3a4a,{side:THREE.DoubleSide});box(0.3,1.7,0.08,cm,w.position.x-0.85,1.85,-3.78);box(0.3,1.7,0.08,cm,w.position.x+0.85,1.85,-3.78);box(1.9,0.08,0.06,dark,w.position.x,2.75,-3.78);}"
     "for(const w of [w1,w2])for(const dx of [-0.2,0.2])box(0.14,0.02,0.1,trimM,w.position.x+dx,1.39,-3.5);")
s = rep('p7', a, b, s)
# the original line declared `dark` after the windows; hoist it
a = "const wood=M(0x4a3222);const cloth=M(0x3d4a5c);const dark=M(0x1c1c20);"
b = "const wood=M(0x4a3222);const cloth=M(0x3d4a5c);"
s = rep('p7', a, b, s)
a = "const winM=new THREE.MeshStandardMaterial({color:0x201810,emissive:0xffc978,emissiveIntensity:1.0,roughness:0.4});"
b = "const dark=M(0x1c1c20);const winM=new THREE.MeshStandardMaterial({color:0x201810,emissive:0xffc978,emissiveIntensity:1.0,roughness:0.4});"
s = rep('p7', a, b, s)

# ---- 4. porch, front door frame, house number, interior trim and detail ----
a = "  /* ---- van ---- */\n  const van=Assets.clone('van','Van');"
b = r"""  /* ---- porch ---- */
  box(2.8,0.1,1.9,roofM,-1,3.25,-2.6);box(3.0,0.08,0.1,trimM,-1,3.2,-1.68);for(const x of [-2.25,0.25]){box(0.14,3.0,0.14,trimM,x,1.7,-1.75,true);box(0.3,0.3,0.3,trimM,x,0.35,-1.75);}
  box(0.1,2.4,0.1,trimM,-1.68,1.2,-3.5);box(0.1,2.4,0.1,trimM,-0.32,1.2,-3.5);box(1.5,0.12,0.14,trimM,-1,2.42,-3.5);/* front door frame */
  plane(0.3,0.16,new THREE.MeshBasicMaterial({map:mkText('1979',96,48,'#2a2420','#d9c7a0','bold 28px monospace')}),-0.05,2.1,-3.36,0);
  box(0.9,0.02,0.5,M(0x5a4030),-1,0.31,-2.4);/* doormat */
  /* ---- interior trim: baseboards, door frames, interior doors ajar ---- */
  const base=M(0xe9e2d4);const bb=(x0,z0,x1,z1)=>{const L=Math.hypot(x1-x0,z1-z0);const b=box(L,0.1,0.05,base,(x0+x1)/2,0.05,(z0+z1)/2);b.rotation.y=-Math.atan2(z1-z0,x1-x0);};
  bb(-5.3,-3.72,-1.7,-3.72);bb(-0.3,-3.72,3.3,-3.72);bb(-5.3,-7.36,-4.4,-7.36);bb(-3.3,-7.36,1.2,-7.36);bb(2.2,-7.36,3.3,-7.36);bb(-5.32,-3.7,-5.32,-7.4);bb(3.32,-3.7,3.32,-7.4);
  bb(-5.3,-7.64,-4.4,-7.64);bb(-3.3,-7.64,-1.7,-7.64);bb(-1.4,-7.64,1.2,-7.64);bb(2.2,-7.64,3.3,-7.64);bb(-5.32,-7.6,-5.32,-10.3);bb(3.32,-7.6,3.32,-10.3);bb(-5.3,-10.32,3.3,-10.32);bb(-1.58,-7.6,-1.58,-10.3);bb(-1.42,-7.6,-1.42,-10.3);
  const jamb=(x,z,ry)=>{const g=new THREE.Group();g.position.set(x,0,z);g.rotation.y=ry;sc.add(g);for(const sx of [-0.56,0.56]){const j=new THREE.Mesh(new THREE.BoxGeometry(0.1,2.25,0.24),trimM);j.position.set(sx,1.12,0);g.add(j);}const h=new THREE.Mesh(new THREE.BoxGeometry(1.25,0.12,0.24),trimM);h.position.set(0,2.3,0);g.add(h);return g;};
  jamb(-3.8,-7.5,0);jamb(1.7,-7.5,0);/* bedroom, bathroom doorways */
  const idoor=(x,z,ry,open)=>{const hg=new THREE.Group();hg.position.set(x,0,z);hg.rotation.y=ry+open;sc.add(hg);const d=new THREE.Mesh(new THREE.BoxGeometry(0.98,2.18,0.06),M(0xf1ece0,{map:mkTex('panel','#f1ece0')}));d.position.set(0.49,1.09,0);hg.add(d);const k=new THREE.Mesh(new THREE.SphereGeometry(0.035,8,8),M(0xc8b060,{metalness:0.8,roughness:0.3}));k.position.set(0.88,1.05,0.06);hg.add(k);};
  idoor(-4.3,-7.5,0,1.25);idoor(1.2,-7.5,0,0.55);
  /* crown line and ceiling per room */
  const crown=M(0xefe9dc);box(4.75,0.08,0.08,crown,-2.875,HGT-0.04,-3.7);box(3.75,0.08,0.08,crown,1.375,HGT-0.04,-3.7);box(0.08,0.08,3.75,crown,-5.3,HGT-0.04,-5.6);box(0.08,0.08,3.75,crown,3.3,HGT-0.04,-5.6);
  /* ---- living room detail ---- */
  box(0.9,0.14,0.5,M(0x5a6a80),-2.3,0.52,-5.1);box(0.9,0.14,0.5,M(0x5a6a80),-2.3,0.52,-6.1);box(0.4,0.3,0.4,M(0x7a3b3b),-2.0,0.65,-6.3);/* cushions */
  box(0.02,0.9,0.02,dark,-4.9,0.45,-4.1);box(0.4,0.35,0.02,M(0x2a2a2e),-4.57,1.1,-6.35);/* lamp cord, tv remote shelf */
  box(1.25,0.75,0.03,dark,-4.58,1.1,-5.6);/* tv bezel */
  plane(0.5,0.4,new THREE.MeshBasicMaterial({map:mkText('MISSING\n\n\nHAVE YOU\nSEEN ME?',128,112,'#efe6d0','#222','bold 11px monospace')}),-2.2,1.6,-3.63,0);box(0.56,0.46,0.03,trimM,-2.2,1.6,-3.66);
  box(0.5,0.5,0.5,M(0x3b2b22),-1.0,0.25,-6.9,true);box(0.08,0.5,0.08,M(0x2f6a3a),-1.0,0.75,-6.9);box(0.5,0.4,0.5,M(0x2f6a3a),-1.0,1.1,-6.9);/* plant */
  box(0.9,0.04,0.3,wood,-5.2,1.0,-5.6);/* shelf under the window */
  /* ---- kitchen detail ---- */
  box(0.6,0.9,0.8,M(0xd8dadc),2.95,0.45,-4.1,true);box(0.6,0.05,0.8,dark,2.95,0.93,-4.1);for(const [dx,dz] of [[-0.15,-0.2],[0.15,-0.2],[-0.15,0.2],[0.15,0.2]])box(0.18,0.02,0.18,M(0x111),2.95+dx,0.96,-4.1+dz);box(0.6,0.5,0.06,M(0xd8dadc),2.95,1.2,-4.5);/* stove */
  for(let i=0;i<4;i++)box(0.03,0.12,0.03,steel,3.22,1.3+Math.floor(i/2)*0.0,-4.95+i*0.6);/* cabinet handles */
  box(0.9,0.8,0.3,new THREE.MeshStandardMaterial({color:0x0a0c14,emissive:0x1a2438,emissiveIntensity:0.5}),3.4,2.0,-5.0);frame(3.42,2.0,-5.0,0.9,0.8);/* window over the counter (frame builder reused; it is axis-aligned so looks like a shelf of trim from inside) */
  box(0.26,0.22,0.26,M(0xf0ece0),1.1,0.9,-5.1);box(0.12,0.16,0.12,M(0x5a3a2a),0.6,0.87,-5.6);/* bowl, mug */
  box(0.5,0.6,0.02,M(0xeaeaea),1.2,2.3,-3.62);plane(0.44,0.54,new THREE.MeshBasicMaterial({map:mkText('DECEMBER\n\nMO TU WE TH FR SA SU\n 1  2  3  4  5  6  7\n 8  9 10 11 12 13 14\n15 16 17 18 19 20 21\n22 23 24 25 26 27 28',160,196,'#f4f0e6','#333','bold 11px monospace')}),1.2,2.3,-3.6,0);
  /* ---- bedroom detail ---- */
  box(0.5,0.1,0.35,M(0xf4f2ec),-3.55,0.64,-9.95);box(1.3,0.3,1.0,M(0x3a4a6a),-3.9,0.6,-8.9);/* second pillow, duvet fold */
  box(1.2,0.9,0.45,wood,-2.2,0.45,-8.1,true);box(0.9,0.9,0.03,new THREE.MeshStandardMaterial({color:0x9fb4c0,metalness:0.9,roughness:0.08}),-2.2,1.5,-7.9);box(1.0,1.0,0.04,trimM,-2.2,1.5,-7.86);/* dresser + mirror */
  box(0.5,0.02,0.4,M(0x6a2f2f),-3.9,0.03,-7.95);plane(0.5,0.4,new THREE.MeshBasicMaterial({map:mkText('SITE 0',128,96,'#1a1c20','#889','bold 22px monospace')}),-5.22,1.7,-9.5,Math.PI/2);box(0.56,0.46,0.03,trimM,-5.24,1.7,-9.5);
  box(0.9,1.2,0.3,M(0x2f3a4a,{side:THREE.DoubleSide}),-5.1,1.9,-8.3);/* curtain on the side window */
  /* ---- bathroom detail ---- */
  for(const [x,z,ry,w] of [[3.3,-9,-Math.PI/2,2.6],[-1.4,-9,Math.PI/2,2.6],[1,-10.3,0,4.6]])plane(w,1.3,in4,x,0.67,z,ry);/* tile wainscot */
  box(0.5,0.6,0.02,new THREE.MeshStandardMaterial({color:0xaab8c4,metalness:0.9,roughness:0.08}),3.3,1.6,-8.2);box(0.56,0.66,0.03,trimM,3.32,1.6,-8.2);/* mirror */
  box(0.04,0.04,1.8,steel,-0.9,2.3,-9.2);box(0.02,1.8,1.4,M(0xcfe0e6,{side:THREE.DoubleSide,transparent:true,opacity:0.85}),-0.55,1.4,-9.4);/* shower curtain */
  box(0.6,0.02,0.4,M(0x9fb8c8),0.0,0.03,-9.2);box(0.3,0.4,0.3,M(0xfafafa),2.4,0.2,-10.0);/* bathmat, bin */
  box(0.2,0.3,0.1,M(0xf0a020,{emissive:0xf0a020,emissiveIntensity:0.15}),2.8,0.95,-8.6);/* a second bottle by the sink */
  /* ---- van ---- */
  const van=Assets.clone('van','Van');"""
s = rep('p7', a, b, s)
wr('p7.js', s)
r = subprocess.run([sys.executable, 'build.py'], capture_output=True, text=True, encoding='utf-8', errors='replace')
print(r.stdout.strip() or r.stderr.strip()); sys.exit(r.returncode)

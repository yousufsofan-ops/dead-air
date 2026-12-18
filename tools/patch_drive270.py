# drive v270: after a job you drive the van home yourself.
# The trip home used to be a 6.5 s shot of the van arriving on its own. Now, when you made it back, a winding night road
# (about 430 m: trees, marker posts, your headlights) leads to the house and you are at the wheel, in the cab.
#   W / S throttle and brake, A / D steer, C switches between the cab and a camera behind the van, mouse looks around.
#   Off the tarmac the van slows and shakes. Near the house the van eases itself into its spot and the old sequence
#   (doors open, crew walks in) carries on. Some nights there is somebody under the lamp by the road, waving.
# If nobody made it back, the van still comes home by itself, as before.
# Idempotent. Needs patch_van250. Run from dead-air/:  python tools/patch_drive270.py && python build.py
import io, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def rd(n): return io.open(os.path.join(ROOT, 'src', n), encoding='utf-8').read()
def wr(n, s): io.open(os.path.join(ROOT, 'src', n), 'w', encoding='utf-8', newline='').write(s)
def rep(s, a, b, tag):
    if b in s: return s
    assert s.count(a) == 1, (tag, s.count(a))
    return s.replace(a, b)

JS = r'''/* ---- drive v270: the road home ---- */
const HOME_Z0=440;
function homeRoadX(z){if(z<80)return 9;const a=Math.min(1,(z-80)/60),s=a*a*(3-2*a);return 9+s*(16*Math.sin((z-80)/52)+7*Math.sin((z-80)/21+1.3));}
function buildHomeRoad(sc,van){const M=(c,o)=>new THREE.MeshStandardMaterial(Object.assign({color:c,roughness:0.95},o||{})),rng=mulberry(1979),dm=new THREE.Object3D(),z1=HOME_Z0+70;
  const g=new THREE.Mesh(new THREE.PlaneGeometry(1000,1000),M(0x152016));g.rotation.x=-Math.PI/2;g.position.set(9,-0.03,260);sc.add(g);
  /* the tarmac: a ribbon along homeRoadX from where the straight outside the house ends */
  {const N=170,z0=80,pos=[],idx=[];for(let i=0;i<=N;i++){const z=z0+(z1-z0)*i/N,x=homeRoadX(z),dx=homeRoadX(z+0.5)-homeRoadX(z-0.5),l=Math.hypot(dx,1);pos.push(x-3.5/l,0.05,z+3.5*dx/l,x+3.5/l,0.05,z-3.5*dx/l);if(i<N){const a=i*2;idx.push(a,a+2,a+1,a+1,a+2,a+3);}}
   const rg=new THREE.BufferGeometry();rg.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));rg.setIndex(idx);rg.computeVertexNormals();const rm=new THREE.Mesh(rg,M(0x23262b));rm.receiveShadow=true;sc.add(rm);}
  const inst=(geo,mat,list)=>{const im=new THREE.InstancedMesh(geo,mat,list.length);im.frustumCulled=false;list.forEach((p,i)=>{dm.position.set(p[0],p[1],p[2]);dm.rotation.set(0,p[3]||0,0);dm.scale.setScalar(p[4]||1);dm.updateMatrix();im.setMatrixAt(i,dm.matrix);});sc.add(im);return im;};
  const dash=[],post=[],tree=[],trunk=[];
  for(let z=86;z<z1;z+=6){const dx=homeRoadX(z+0.5)-homeRoadX(z-0.5);dash.push([homeRoadX(z),0.07,z,Math.atan2(dx,1)]);}
  for(let z=84;z<z1;z+=11){const x=homeRoadX(z),dx=homeRoadX(z+0.5)-homeRoadX(z-0.5),l=Math.hypot(dx,1);for(const s of [-1,1])post.push([x+s*4.4/l,0.4,z-s*4.4*dx/l,0]);}
  for(let i=0;i<300;i++){const z=96+rng()*(z1-96),x=homeRoadX(z),s=rng()<0.5?-1:1,off=7.5+rng()*rng()*55,sc2=0.8+rng()*0.9;tree.push([x+s*off,3.2*sc2+0.8,z,rng()*6,sc2]);trunk.push([x+s*off,0.6,z,0,sc2]);}
  inst(new THREE.BoxGeometry(0.16,0.07,2.4),M(0xb8b090,{emissive:0x444033,emissiveIntensity:0.3}),dash);
  inst(new THREE.BoxGeometry(0.09,0.8,0.09),M(0xd8d8d0,{emissive:0x8a8a80,emissiveIntensity:0.5}),post);
  inst(new THREE.ConeGeometry(1.7,6.4,7),M(0x12281a),tree);inst(new THREE.CylinderGeometry(0.22,0.3,1.4,6),M(0x1c140e),trunk);
  /* one lamp on the way, and some nights somebody under it */
  const tz=205,tx=homeRoadX(tz),tdx=homeRoadX(tz+0.5)-homeRoadX(tz-0.5),tl=Math.hypot(tdx,1),lx=tx-5.4/tl,lz=tz+5.4*tdx/tl;
  const pole=new THREE.Mesh(new THREE.CylinderGeometry(0.07,0.09,5,6),M(0x1a1c20));pole.position.set(lx,2.5,lz);sc.add(pole);const head=new THREE.Mesh(new THREE.BoxGeometry(0.9,0.12,0.3),M(0xdfe8ff,{emissive:0xdfe8ff,emissiveIntensity:1.4}));head.position.set(lx+0.4,4.95,lz);sc.add(head);
  const ll=new THREE.PointLight(0xd8e8ff,1.5,16,2);ll.position.set(lx+0.5,4.6,lz);sc.add(ll);
  let twin=null;if(Math.random()<0.6){try{twin=Assets.rig('player');applyCosmetics(twin.root,S.cos);enhanceRig(twin.root,'player');twin.root.position.set(lx+0.9,0,lz-0.6);twin.root.rotation.y=Math.atan2(homeRoadX(tz+14)-(lx+0.9),tz+14-(lz-0.6));sc.add(twin.root);twin.play('wave',0);}catch(e){twin=null;}}
  /* a clearer windscreen for whoever is driving */van.traverse(o=>{if(o.isMesh&&o.material&&o.material.name==='kx_van_glass'){o.material=o.material.clone();o.material.opacity=0.12;}});
  /* the glow of the dash, so the cab is not a black hole */const cl=new THREE.PointLight(0xffc890,0,3.2,2);cl.position.set(0.2,1.5,1.25);van.add(cl);
  return {twin,tz,cl};}
function homeDriveStart(H){const z=HOME_Z0,dx=homeRoadX(z+0.5)-homeRoadX(z-0.5);H.phase='steer';H.drv={x:homeRoadX(z),z,th:Math.atan2(-dx,-1),v:0,st:0,ly:0,lp:0,cab:true,cWas:false,acc:0,said:0};H.sc.van.rotation.order='YXZ';for(const l of H.sc.hl){l.target.position.set(l.position.x*2.2,0.5,30);l.angle=0.62;}if(TOUCH.on){$('touchUI').style.display='block';$('home').classList.add('fps');}
  try{const c=Aud.ctx;if(c){const o=c.createOscillator(),o2=c.createOscillator(),f=c.createBiquadFilter(),gn=c.createGain();o.type='sawtooth';o2.type='square';o.frequency.value=40;o2.frequency.value=20;f.type='lowpass';f.frequency.value=180;gn.gain.value=0;o.connect(f);o2.connect(f);f.connect(gn);gn.connect(Aud.master);o.start();o2.start();H.drv.eng={o,o2,f,gn};}}catch(e){}
  homeSub('Drive home. W / S: go and brake · A / D: steer · C: camera');}
function homeDriveStop(H){const e=H.drv&&H.drv.eng;if(e){try{const t=Aud.ctx.currentTime;e.gn.gain.setTargetAtTime(0,t,0.25);e.o.stop(t+1.5);e.o2.stop(t+1.5);}catch(x){}H.drv.eng=null;}$('homeLbl').textContent='03:12 · HOME';}
function homeSteerTick(H,dt){const sc=H.sc,van=sc.van,d=H.drv,road=sc.road;
  let thr=0,st=0;if(K.KeyW||K.ArrowUp)thr+=1;if(K.KeyS||K.ArrowDown)thr-=1;if(K.KeyA||K.ArrowLeft)st+=1;if(K.KeyD||K.ArrowRight)st-=1;if(TOUCH.mx||TOUCH.my){st-=TOUCH.mx;thr-=TOUCH.my;}if(GP.mx||GP.my){st-=GP.mx;thr-=GP.my;}thr=clamp(thr,-1,1);st=clamp(st,-1,1);
  if(K.KeyC&&!d.cWas)d.cab=!d.cab;d.cWas=!!K.KeyC;
  const rdx=homeRoadX(d.z+0.5)-homeRoadX(d.z-0.5),lat=(d.x-homeRoadX(d.z))/Math.hypot(rdx,1),off=Math.abs(lat)>3.7,v0=d.v;
  if(d.park){/* home: the van takes itself the last few metres */d.v=lerp(d.v,0,1-Math.exp(-1.6*dt));const k=1-Math.exp(-1.8*dt);d.x=lerp(d.x,9,k);d.z=lerp(d.z,6,k);let da=Math.PI-d.th;da=Math.atan2(Math.sin(da),Math.cos(da));d.th+=da*k;d.st=lerp(d.st,0,k);
    if(Math.hypot(d.x-9,d.z-6)<0.2){van.position.set(9,0,6);van.rotation.set(0,Math.PI,0);homeDriveStop(H);if(road&&road.cl)road.cl.intensity=0;H.phase='park';H.t=0;H.look.set(9,1,6);Aud.ui('click');homeSub('');return;}}
  else{const vmax=off?8:21;if(thr>0)d.v+=7.5*dt*Math.max(0,1-d.v/vmax)*thr;else if(thr<0){if(d.v>0.4)d.v-=15*dt;else d.v=Math.max(-5,d.v-4*dt);}else d.v-=Math.sign(d.v)*Math.min(Math.abs(d.v),1.4*dt);
    if(off&&d.v>vmax)d.v-=12*dt;d.st=lerp(d.st,st,1-Math.exp(-6*dt));const sp=Math.abs(d.v);d.th+=d.st*Math.min(1,sp/6)*Math.max(0.3,1.15-0.035*sp)*Math.sign(d.v||1)*dt;
    d.x+=Math.sin(d.th)*d.v*dt;d.z+=Math.cos(d.th)*d.v*dt;
    if(Math.abs(lat)>15){d.x-=Math.sign(lat)*(Math.abs(lat)-15);d.v*=Math.max(0,1-3*dt);}if(d.z>HOME_Z0+50){d.z=HOME_Z0+50;d.v=Math.min(d.v,0);}
    if(d.z<36&&!d.near){d.near=true;homeSub('Home. Ease off.');}if(d.z<=15||H.t>300)d.park=true;
    if(H.t>7&&d.said<1){d.said=1;Aud.radioStatic(1.4,0.2);setTimeout(()=>{if(G.home===H&&H.phase==='steer'){Aud.radioClick();homeSub('[radio] "Recovery team, you are clear. Lights on. Straight home."');}},1300);}
    if(H.t>16&&d.said<2){d.said=2;homeSub('');}}
  d.acc=lerp(d.acc,(d.v-v0)/Math.max(dt,0.001),1-Math.exp(-5*dt));const sp=Math.abs(d.v),rough=off&&sp>1?1:0;
  van.position.set(d.x,rough*Math.abs(Math.sin(H.t*23))*0.05,d.z);van.rotation.set(clamp(-d.acc*0.004,-0.05,0.05)+rough*Math.sin(H.t*31)*0.012,d.th,clamp(d.st*sp*0.0028,-0.06,0.06));
  for(const l of sc.hl){l.intensity=4.2;l.distance=70;}if(road&&road.cl)road.cl.intensity=0.55;
  if(d.eng){const t=Aud.ctx.currentTime;d.eng.o.frequency.setTargetAtTime(38+sp*3.1+(thr>0?6:0),t,0.08);d.eng.o2.frequency.setTargetAtTime(19+sp*1.55,t,0.08);d.eng.f.frequency.setTargetAtTime(150+sp*14,t,0.1);d.eng.gn.gain.setTargetAtTime(0.05+0.03*Math.abs(thr)+(rough?0.03:0),t,0.1);}
  if(road&&road.twin){road.twin.mixer.update(dt);if(d.z<road.tz-9)road.twin.root.visible=false;}
  $('homeLbl').textContent='03:12 · HOME '+Math.max(0,Math.round(d.z-6))+' m · '+Math.round(sp*3.6)+' km/h';
  /* camera */const locked=document.pointerLockElement===$('gl')||G.fallbackLook||NOLOCK;if(locked){const sens=S.set.sens*0.0022;d.ly=clamp(d.ly-mouseDX*sens,-2.0,2.0);d.lp=clamp(d.lp-mouseDY*sens*(S.set.invertY?-1:1),-0.7,0.6);}mouseDX=mouseDY=0;
  van.updateMatrixWorld(true);const fx=Math.sin(d.th),fz=Math.cos(d.th);
  if(d.cab){G.cam.position.set(0.5,1.62,0.95);van.localToWorld(G.cam.position);G.cam.rotation.order='YXZ';G.cam.rotation.set(d.lp-van.rotation.x,d.th+Math.PI+d.ly,-van.rotation.z*0.7);}
  else{H.camA.set(d.x-fx*9,4.2,d.z-fz*9);G.cam.position.lerp(H.camA,1-Math.exp(-5*dt));G.cam.lookAt(d.x+fx*5,1.7,d.z+fz*5);}}
'''
s = rd('p7.js')
s = rep(s, "function homeSurvivors(r){", JS + "function homeSurvivors(r){", 'js')
s = rep(s, "return {van,doors,hl,tail,", "const road=buildHomeRoad(sc,van);return {road,van,doors,hl,tail,", 'build')
s = rep(s, "homeSub(r.failed?'The van takes the long way home.':'The van takes the long way home. Nobody talks.');",
        "if(r.failed)homeSub('The van takes the long way home.');else homeDriveStart(H);", 'start')
s = rep(s, "if(H.phase==='drive'){const T=6.5;", "if(H.phase==='steer'){homeSteerTick(H,dt);}\n  else if(H.phase==='drive'){const T=6.5;", 'tick')
s = rep(s, "if(H.phase!=='explore'&&H.phase!=='sleep'){G.cam.position.lerp(H.camA,", "if(H.phase!=='explore'&&H.phase!=='sleep'&&H.phase!=='steer'){G.cam.position.lerp(H.camA,", 'cam')
s = rep(s, "function homeConfirm(){const H=G.home;if(!H||H.done)return;", "function homeConfirm(){const H=G.home;if(!H||H.done)return;if(H.phase==='steer'){if(document.pointerLockElement!==$('gl')&&!NOLOCK&&!TOUCH.on)requestLock();return;}", 'confirm')
s = rep(s, "function homeEnd(){const H=G.home;if(!H||H.done)return;H.done=true;", "function homeEnd(){const H=G.home;if(!H||H.done)return;H.done=true;homeDriveStop(H);", 'end')
s = rep(s, "||(e.code==='Space'&&H.phase!=='explore')){if(e.repeat)return;", "||(e.code==='Space'&&H.phase!=='explore'&&H.phase!=='steer')){if(e.repeat)return;", 'space')
wr('p7.js', s)
print('patched')

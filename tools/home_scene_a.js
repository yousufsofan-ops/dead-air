function buildHomeScene(){clearScene();const sc=G.scene;sc.background=new THREE.Color(0x03050a);sc.fog=new THREE.FogExp2(0x03050a,0.02);
  sc.add(new THREE.AmbientLight(0x304060,0.3));sc.add(new THREE.HemisphereLight(0x25345a,0x050604,0.3));
  const cols=[];const M=(c,o)=>new THREE.MeshStandardMaterial(Object.assign({color:c,roughness:0.9},o||{}));
  const box=(w,h,d,m,x,y,z,solid)=>{const b=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),m);b.position.set(x,y,z);b.castShadow=b.receiveShadow=true;sc.add(b);if(solid)cols.push({x0:x-w/2,x1:x+w/2,z0:z-d/2,z1:z+d/2});return b;};
  const plane=(w,h,mat,x,y,z,ry,rx)=>{const p=new THREE.Mesh(new THREE.PlaneGeometry(w,h),mat);p.position.set(x,y,z);p.rotation.set(rx||0,ry||0,0);sc.add(p);return p;};
  const label=(txt,w,h,cw,ch,bg,fg,font,x,y,z,ry)=>plane(w,h,new THREE.MeshBasicMaterial({map:mkText(txt,cw,ch,bg,fg,font)}),x,y,z,ry);
  /* ---- ground and road ---- */
  const grass=new THREE.Mesh(new THREE.PlaneGeometry(160,160),new THREE.MeshStandardMaterial({map:mkTex('concrete','#0c150d'),roughness:1}));grass.rotation.x=-Math.PI/2;grass.receiveShadow=true;sc.add(grass);
  box(7,0.06,140,M(0x14161a),9,0.03,10);box(6,0.05,4,M(0x1c1e22),4.5,0.04,4);for(let z=-50;z<60;z+=6)box(0.16,0.07,2.4,M(0xb8b090,{emissive:0x444033,emissiveIntensity:0.3}),9,0.07,z);
  /* ---- the house: one modelled asset, models/home/house.glb (source: assets_src/build_house.py) ---- */
  const src=Assets.g.home.scene;const house=src.clone(true);sc.add(house);const part=n=>house.getObjectByName(n);
  if(!src.userData.tuned){src.userData.tuned=true;src.traverse(o=>{if(!o.isMesh)return;const m=o.material,n=m.name||'';if(/^hm_lamp/.test(n))m.emissiveIntensity=2.2;if(n==='hm_glass_attic')m.emissiveIntensity=1.3;if(/^hm_glass/.test(n)){m.side=THREE.DoubleSide;}});}
  house.traverse(o=>{if(o.isMesh){o.castShadow=!/^hm_(lamp|shade|glass)/.test(o.material.name||'');o.receiveShadow=true;}});
  /* the four big lamps throw real shadows (more than four shadowed point lights is a cliff: 8 cost 130 ms a frame). The maps are static and only redrawn while a door or a body moves */
  const sl=[];const sh=(l,dyn)=>{sc.add(l);l.userData.dyn=dyn;if(S.set.gfx>=2){l.castShadow=true;l.shadow.mapSize.set(S.set.gfx>=3?1024:512,S.set.gfx>=3?1024:512);l.shadow.bias=-0.005;l.shadow.normalBias=0.03;l.shadow.camera.near=0.05;l.shadow.camera.far=l.distance||12;l.shadow.autoUpdate=false;l.shadow.needsUpdate=true;sl.push(l);}return l;};
  /* hinged parts were exported with their origin on the hinge */
  const hinge=new THREE.Group();hinge.position.set(-1.6,0,-3.5);sc.add(hinge);{const d=part('HM_FrontDoor');if(d){d.position.set(0,0,0);hinge.add(d);}}
  const cabHinge=new THREE.Group();cabHinge.position.set(3.05,1.75,-9.31);sc.add(cabHinge);{const d=part('HM_CabDoor');if(d){d.position.set(0,0,0);cabHinge.add(d);}}
  /* collision (plan view boxes: x0,x1,z0,z1) */
  for(const [x0,x1,z0,z1] of [
    [-5.625,-1.6,-3.625,-3.375],[-0.4,3.625,-3.625,-3.375],[-5.625,3.625,-10.625,-10.375],[-5.625,-5.375,-10.5,-3.5],[3.375,3.625,-10.5,-3.5],/* shell */
    [-5.5,-4.3,-7.575,-7.425],[-3.3,1.2,-7.575,-7.425],[2.2,3.5,-7.575,-7.425],[-1.575,-1.425,-10.4,-7.5],/* partitions */
    [-5.345,-4.795,-6.1,-4.8],[-2.76,-1.8,-6.72,-4.48],[-3.75,-3.05,-6.15,-5.05],[-4.97,-4.83,-4.17,-4.03],[-3.1,-1.5,-7.42,-7.12],[-1.2,-0.7,-7.25,-6.75],/* living room */
    [2.76,3.375,-6.6,-4.55],[2.74,3.375,-4.51,-3.77],[2.44,3.26,-7.37,-6.67],[0.3,1.5,-5.85,-4.95],[0.69,1.11,-4.81,-4.39],[0.69,1.11,-6.41,-5.99],/* kitchen */
    [-5.3,-3.8,-10.34,-8.27],[-3.74,-3.26,-10.18,-9.72],[-2.2,-1.575,-10.1,-8.9],[-2.8,-1.6,-8.06,-7.6],/* bedroom */
    [2.85,3.375,-9.45,-8.55],[0.98,1.42,-10.35,-9.65],[-1.4,-0.6,-10.06,-8.34],/* bathroom */
    [-2.32,-2.18,-3.33,-1.68],[0.18,0.32,-3.33,-1.68],[-8,-2.4,-1.26,-1.1],[0.4,1.1,-1.26,-1.1],[-8.05,-7.9,-13.2,-1.2],/* porch rails, fence */
    [6.5,6.7,1.9,2.1],[12.7,12.9,11.9,12.1],[3.8,4.5,-5.5,-4.1],[-6.45,-6.35,1.5,1.65],[-10.35,-9.65,-6.35,-5.65],[6.7,7.3,-11.3,-10.7],[-12.25,-11.75,5.75,6.25],[15.7,16.3,-4.3,-3.7]/* mailbox, street lamp, bins, sign, trees */
  ])cols.push({x0,x1,z0,z1});
  /* ---- things that change from night to night stay in code ---- */
  const dark=M(0x1c1c20),wood=M(0x33200f,{roughness:0.6}),cup=M(0xe8e0d0,{roughness:0.5}),trimM=M(0x1a120e);
  const porch=new THREE.PointLight(0xffc070,1.6,12,2);porch.position.set(-1,2.7,-2.6);sh(porch,'door');
  label('1979',0.3,0.16,96,48,'#2a2420','#d9c7a0','bold 28px monospace',-0.05,2.1,-3.295,0);
  label('PROPERTY OF\nDEAD AIR\nRECOVERY SVCS\n\nUNIT 0312',0.46,0.46,160,160,'#cfc8b0','#3a1512','bold 17px monospace',-6.4,0.9,1.615,0);
  /* TV: live static on the console's screen */
  const tvC=document.createElement('canvas');tvC.width=tvC.height=64;const tvTex=new THREE.CanvasTexture(tvC);plane(0.74,0.54,new THREE.MeshBasicMaterial({map:tvTex}),-4.762,0.53,-5.65,Math.PI/2);
  const spot=(c,i,d,ang,x,y,z,tx,ty,tz)=>{const l=new THREE.SpotLight(c,i,d,ang,0.7,2);l.position.set(x,y,z);l.target.position.set(tx,ty,tz);sc.add(l);sc.add(l.target);return l;};/* small lamps are aimed spots, so none of them shines through the wall behind it */
  spot(0x9fb8ff,1.3,5,1.15,-4.7,0.6,-5.65,-2,0.5,-5.65);
  if(S.ending){const c=new THREE.Mesh(new THREE.CylinderGeometry(0.045,0.045,0.09,12),cup);c.position.set(-3.3,0.485,-5.4);sc.add(c);}/* a second cup you did not pour */
  /* the crew photo: on the wall, or face-down on the table after a run where you died */if(S.lastDied){box(0.3,0.018,0.24,M(0x2a2622),-3.55,0.455,-5.95);}else{label('CREW  ·  1979\n'+(S.lastSite?S.lastSite.slice(0,14):'DEAD AIR'),0.3,0.24,128,96,'#3b3a36','#cfc8b8','bold 11px monospace',-5.345,1.5,-6.6,Math.PI/2);box(0.03,0.3,0.36,trimM,-5.362,1.5,-6.6);}
  /* someone moved a chair to face the TV after Site Zero */if(S.ending){box(0.45,0.05,0.45,wood,-3.4,0.45,-4.5,true);box(0.05,0.5,0.45,wood,-3.18,0.7,-4.5);for(const [dx,dz] of [[-0.2,-0.2],[0.2,-0.2],[-0.2,0.2],[0.2,0.2]])box(0.04,0.45,0.04,wood,-3.4+dx,0.22,-4.5+dz);}
  spot(0xffd9a0,1.5,5,1.1,-4.9,1.55,-4.1,-4.9,0,-4.1);spot(0xffd9a0,0.7,3,1.0,-4.9,1.75,-4.1,-4.9,3,-4.1);
  label('DEAD AIR RECOVERY\nWE BRING IT BACK',0.9,0.6,256,160,'#20262c','#d9a441','bold 26px monospace',-5.345,1.9,-4.6,Math.PI/2);
  label(S.ending?'03:13':'03:12',0.36,0.36,128,128,'#f0ece0','#202020','bold 40px monospace',-4.95,2.35,-3.68,Math.PI);
  label('MISSING\n\n\nHAVE YOU\nSEEN ME?',0.5,0.4,128,112,'#efe6d0','#222','bold 11px monospace',-2.2,1.6,-3.66,Math.PI);

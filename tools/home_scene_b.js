  /* kitchen: the note, the calendar, a place set for every time you did not come back */
  plane(0.34,0.3,new THREE.MeshBasicMaterial({map:mkText(homeNoteText(),128,112,S.prestige>=3?'#e8dcc0':'#f4eecb',S.prestige>=2?'#5a1010':'#222',(S.prestige>=1?'italic ':'')+'bold 15px '+(S.prestige>=3?'cursive':'monospace'))}),2.435,1.35,-6.85,-Math.PI/2);
  label('DECEMBER\n\nMO TU WE TH FR SA SU\n 1  2  3  4  5  6  7\n 8  9 10 11 12 13 14\n15 16 17 18 19 20 21\n22 23 24 25 26 27 28',0.44,0.54,160,196,'#f4f0e6','#333','bold 11px monospace',0.45,2.0,-3.65,Math.PI);
  for(let i=0;i<Math.min(3,S.deaths||0);i++){const pl=new THREE.Mesh(new THREE.CylinderGeometry(0.13,0.13,0.015,16),cup);pl.position.set(0.9+(i%2?0.36:-0.36),0.783,-5.4+(i<2?-0.3:0.3));sc.add(pl);}
  /* bedroom */
  spot(0xffc080,1.2,4.5,1.2,-3.6,0.95,-10.0,-3.6,0.3,-8.6);
  label(S.ending?'03:13':'03:12',0.28,0.12,128,56,'#100808','#ff3020','bold 34px monospace',-3.35,0.68,-9.765,0);
  label('SITE 0',0.5,0.4,128,96,'#1a1c20','#889','bold 22px monospace',-5.345,1.7,-9.5,Math.PI/2);
  /* bathroom: the bottle you are here for */
  const pill=new THREE.Mesh(new THREE.CylinderGeometry(0.035,0.035,0.11,10),new THREE.MeshStandardMaterial({color:0xf08a20,emissive:0xf08a20,emissiveIntensity:0.25}));pill.position.set(3.2,1.615,-9.0);sc.add(pill);const pillCap=new THREE.Mesh(new THREE.CylinderGeometry(0.037,0.037,0.03,10),M(0xffffff));pillCap.position.set(3.2,1.685,-9.0);sc.add(pillCap);
  const pillL=new THREE.PointLight(0xffb060,0.35,1.2,2);pillL.position.set(3.1,1.7,-9.0);sc.add(pillL);
  /* room lights (fixtures are in the model) */
  const lr=new THREE.PointLight(0xffd9a0,1.1,9,2);lr.position.set(-3,2.75,-5.5);sh(lr,'door');const kl=new THREE.PointLight(0xf0f4ff,0.9,8,2);kl.position.set(1.5,2.75,-5.5);sh(kl,'door');
  const bl=new THREE.PointLight(0xffc080,0.35,6,2);bl.position.set(-3.5,2.7,-9);sc.add(bl);const wl=new THREE.PointLight(0xdfe8ff,1.0,6,2);wl.position.set(1,2.75,-9);sh(wl,'cab');
  /* ---- the street: lamp, neighbours built from the same house, moon, stars ---- */
  const lamp=new THREE.SpotLight(0xd8e8ff,1.4,22,0.7,0.5,1.5);lamp.position.set(11.4,4.9,12);lamp.target.position.set(11,0,12);sc.add(lamp);sc.add(lamp.target);
  {const ext=['HM_Shell','HM_Ext','HM_Glass','HM_FrontDoor'].map(n=>src.getObjectByName(n)).filter(Boolean);
    const winLit=new THREE.MeshStandardMaterial({color:0x201810,emissive:0xffc070,emissiveIntensity:0.7,roughness:0.5}),winDark=new THREE.MeshStandardMaterial({color:0x05070c,emissive:0x0c1422,emissiveIntensity:0.5,roughness:0.2});
    [[-22,-14,0.5,1,1],[24,-16,-0.45,-1,0],[-26,10,1.2,1,0],[28,6,-1.3,-1,1]].forEach(([x,z,ry,flip,lit])=>{
      if(S.set.gfx<1||!ext.length){box(8,4,6,M(0x2a2a2e),x,2,z);box(0.8,0.8,0.1,winLit,x+1.5,2.2,z+3.06);return;}
      const g=new THREE.Group();for(const o of ext){const c=o.clone(true);if(o.name==='HM_Glass')c.traverse(m=>{if(m.isMesh)m.material=(lit&&/warm|attic/.test(m.material.name))?winLit:winDark;});c.traverse(m=>{if(m.isMesh){m.castShadow=false;}});g.add(c);}
      g.scale.x=flip;g.position.set(flip,0,7);/* house centre onto the pivot */const piv=new THREE.Group();piv.add(g);piv.position.set(x,0,z);piv.rotation.y=ry;sc.add(piv);});}
  const moon=new THREE.Mesh(new THREE.SphereGeometry(2.2,16,16),new THREE.MeshBasicMaterial({color:0xdfe6f0,fog:false}));moon.position.set(-38,34,-70);sc.add(moon);const ml=new THREE.DirectionalLight(0x6f83b0,0.35);ml.position.set(-30,40,-50);sc.add(ml);
  {const n=400,pos=new Float32Array(n*3);for(let i=0;i<n;i++){const a=Math.random()*TAU,e=0.15+Math.random()*1.3,r=120;pos[i*3]=Math.cos(a)*Math.cos(e)*r;pos[i*3+1]=Math.sin(e)*r;pos[i*3+2]=Math.sin(a)*Math.cos(e)*r;}const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(pos,3));sc.add(new THREE.Points(g,new THREE.PointsMaterial({color:0xaab4c8,size:0.9,sizeAttenuation:true,fog:false})));}
  /* ---- van ---- */

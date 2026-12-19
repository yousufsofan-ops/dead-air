/* ================= ASSETS (Blender GLB) ================= */
const LOOT_MESH=['camera_b','vial','badge','wrench','ledger','tin','bunny','radio_h','sextant','film','mineral','typewriter','jar','doll','blade','clock','bust','drive','statue','coil','painting','cryo','meteorite','visor','organ','cube','map','egg','ledger','anchor','tape','camera_w','mask','phone_b','photo','key'];
const COS_MESH={hair:['Hair_Buzz','Hair_Mop','Hair_Ponytail',null,'Hair_Mohawk','Hair_Beanie','Hair_Afro','Hair_Bun','Hair_Long','Hair_Braids'],face:[null,'Face_Grin','Face_Worried','Face_Mustache','Face_Goggles','Face_Bandana','Face_GasMask','Face_Hockey','Face_Shades','Face_Monocle','Face_Clown','Face_Eyepatch','Face_Beard','Face_Company'],outfit:[null,'Outfit_Explorer','Outfit_Hazmat','Outfit_Expedition','Outfit_Office','Outfit_Pajamas','Outfit_Tux','Outfit_Knight','Outfit_Hoodie','Outfit_Company'],helmet:[null,'Helmet_HardHat','Helmet_Oversized','Helmet_MinerLamp','Helmet_Colander','Helmet_Cone','Helmet_TopHat','Helmet_Crown','Helmet_CatEars','Helmet_Horns','Helmet_Halo','Helmet_Party','Helmet_Astro','Helmet_Viking','Helmet_Chef','Helmet_Bucket'],pack:['Pack_Standard','Pack_Ridiculous','Pack_Duffel','Pack_Purse','Pack_Propane','Pack_Jetpack','Pack_Coffin','Pack_Teddy','Pack_Rocket'],acc:[null,'Acc_Glow','Acc_Lanyard','Acc_Fanny','Acc_Scarf','Acc_Duck','Acc_Cape','Acc_Wings','Acc_Bowtie','Acc_Medal','Acc_Chain','Acc_Tail','Acc_Badge']};
const Assets={g:{},ready:false,err:null,prog:0,
 files:{player:'player/player.glb',van:'vehicles/van.glb',props:'props/props.glb',loot:'loot/loot.glb',echo:'creatures/echo.glb',crawler:'creatures/crawler.glb',lighteater:'creatures/lighteater.glb',window:'creatures/window.glb',hound:'creatures/hound.glb',stack:'creatures/stack.glb',drifter:'creatures/drifter.glb',warden:'creatures/warden.glb',mourner:'creatures/mourner.glb',hanger:'creatures/hanger.glb',collector:'creatures/collector.glb',sleeper:'creatures/sleeper.glb',mimic:'creatures/mimic.glb',swarm:'creatures/swarm.glb',burrower:'creatures/burrower.glb',twin:'creatures/twin.glb',home:'home/house.glb',kit:'kit/kit.glb'},
 load(onDone,onProg){const L=new THREE.GLTFLoader();if(THREE.DRACOLoader){const d=new THREE.DRACOLoader();d.setDecoderPath('https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/libs/draco/');L.setDRACOLoader(d);}
  const keys=Object.keys(this.files);let done=0,idx=0,active=0;const self=this;
  const finish=(k,g)=>{g.scene.traverse(o=>{if(o.isMesh){o.castShadow=true;o.receiveShadow=true;if(o.material&&o.material.transparent){o.material.depthWrite=false;}if(/^(props|kit|loot|home|van)$/.test(k))for(const pm of (Array.isArray(o.material)?o.material:[o.material]))propDetail(pm);}});self.g[k]=g;done++;self.prog=done/keys.length;onProg&&onProg(self.prog);if(done===keys.length){self.ready=true;onDone();}};
  const one=(k,tries)=>{active++;L.load('models/'+self.files[k]+'?v=23',g=>{active--;finish(k,g);next();},undefined,e=>{active--;if(tries<3){setTimeout(()=>one(k,tries+1),800*(tries+1));}else{self.err='Failed to load models/'+self.files[k]+' after 3 tries. Check your connection and reload.';onProg&&onProg(self.prog);console.error(e);}});};
  const next=()=>{while(active<4&&idx<keys.length){one(keys[idx++],0);}};next();},
 node(lib,name){const g=this.g[lib];if(!g)return null;let o=(this.g.kit&&(lib==='props'||lib==='loot')&&this.g.kit.scene.getObjectByName((lib==='loot'?'nl_':'np_')+name))||g.scene.getObjectByName(name);if(!o&&lib==='props'&&name==='window_frame')o=g.scene.children.find(c=>c.name.indexOf('window')===0);if(!o&&lib==='props'&&this.g.kit)o=this.g.kit.scene.getObjectByName(name);return o;},
 clone(lib,name){const o=this.node(lib,name);if(!o){const m=new THREE.Mesh(new THREE.BoxGeometry(0.4,0.4,0.4),new THREE.MeshStandardMaterial({color:0xff00ff}));return m;}const c=o.clone();c.position.set(0,0,0);if(name!=='Door_L'&&name!=='Door_R')c.rotation.set(0,0,0);const noCast=lib==='props'&&/^(lamp|lamp_emergency|vent|doorframe|window_frame|beacon|lamppost|sample_station)$/.test(name);c.traverse(m=>{if(m.isMesh){m.castShadow=!noCast;m.receiveShadow=true;}});return c;},
 rig(lib){const g=this.g[lib];if(!g)return null;const root=THREE.SkeletonUtils.clone(g.scene);const mixer=new THREE.AnimationMixer(root);const acts={};for(const c of g.animations){const nm=c.name.split('|').pop().replace(/^.*\./,'');acts[nm]=mixer.clipAction(c);acts[c.name]=acts[nm];}root.traverse(m=>{if(m.isMesh){m.castShadow=true;m.receiveShadow=true;m.frustumCulled=false;}});return {root,mixer,acts,cur:null,play(n,fade,once){const a=this.acts[n];if(!a||a===this.cur)return;if(this.cur)this.cur.fadeOut(fade||0.2);a.reset();a.setLoop(once?THREE.LoopOnce:THREE.LoopRepeat);a.clampWhenFinished=!!once;a.fadeIn(fade||0.2).play();this.cur=a;}};},
 bbox:{},size(lib,name){const k=lib+':'+name;if(this.bbox[k])return this.bbox[k];const o=this.node(lib,name);if(!o){return this.bbox[k]={r:0.2,h:0.3};}const b=new THREE.Box3().setFromObject(o);const s=new THREE.Vector3();b.getSize(s);return this.bbox[k]={r:Math.max(s.x,s.z)/2,h:s.y,minY:b.min.y};}
};
/* ================= SHADERS ================= */
const SHU={time:{value:0}};
const CR_SHADE={echo:{rim:0x3050c0,rp:3.0,rs:0.7,bump:0.3},crawler:{rim:0xa05010,rp:3.5,rs:0.5,bump:0.35},lighteater:{rim:0xff6a10,rp:2.5,rs:0.6,pulse:0.9,bump:0.4,vein:0xff6a10},window:{rim:0xd0d0e0,rp:4.0,rs:0.5,bump:0.2},hound:{rim:0x40ff70,rp:3.5,rs:0.5,bump:0.35},stack:{rim:0xffb040,rp:4.0,rs:0.25,bump:0.1},drifter:{rim:0x60e0ff,rp:2.0,rs:1.4,pulse:0.6,bump:0.15,vein:0x60e0ff},warden:{rim:0xff3010,rp:3.0,rs:0.8,pulse:0.7,bump:0.3,vein:0xff2010},mourner:{rim:0x8040c0,rp:3.5,rs:0.6,bump:0.25},hanger:{rim:0x706050,rp:4.0,rs:0.3,bump:0.4},collector:{rim:0xffb020,rp:3.5,rs:0.5,bump:0.3},sleeper:{rim:0xff5010,rp:3.0,rs:0.5,pulse:0.5,bump:0.35,vein:0xff5010},mimic:{rim:0xd0a040,rp:4.0,rs:0.3,bump:0.15},swarm:{rim:0x80ff80,rp:2.0,rs:0.7,pulse:0.5,bump:0},burrower:{rim:0x806040,rp:3.5,rs:0.5,bump:0.4},twin:{rim:0xff4040,rp:4.5,rs:0.3,bump:0.15},player:{rim:0x4060a0,rp:4.0,rs:0.35,bump:0.12}};
function enhanceRig(root,kind){const cfg=CR_SHADE[kind]||CR_SHADE.player;const dis={value:0};root.userData.dissolve=dis;const hit={value:0};root.userData.hit=hit;const veinC=new THREE.Color(cfg.vein||0x000000);
  root.traverse(m=>{if(!m.isMesh&&!m.isSkinnedMesh)return;if(!m.material)return;m.material=m.material.clone();const mat=m.material;const pulse=(cfg.pulse&&mat.emissive&&(mat.emissive.r+mat.emissive.g+mat.emissive.b)>0.3)?cfg.pulse:0;const rimC=new THREE.Color(cfg.rim);
    mat.onBeforeCompile=sh=>{sh.uniforms.uTime=SHU.time;sh.uniforms.uRim={value:rimC};sh.uniforms.uRimP={value:cfg.rp};sh.uniforms.uRimS={value:cfg.rs*(cfg.pulse?1:0.35)};sh.uniforms.uPulse={value:pulse};sh.uniforms.uDis=dis;sh.uniforms.uHit=hit;sh.uniforms.uBump={value:cfg.bump||0};sh.uniforms.uVein={value:veinC};
      sh.vertexShader=('varying vec3 vWp;\n'+sh.vertexShader).replace('#include <project_vertex>','#include <project_vertex>\nvWp=(modelMatrix*vec4(transformed,1.0)).xyz;');
      sh.fragmentShader=('uniform float uTime;uniform vec3 uRim;uniform float uRimP;uniform float uRimS;uniform float uPulse;uniform float uDis;uniform float uHit;uniform float uBump;uniform vec3 uVein;varying vec3 vWp;\nfloat hash3(vec3 p){return fract(sin(dot(p,vec3(12.9898,78.233,45.164)))*43758.5453);}\nfloat vnoise(vec3 p){vec3 i=floor(p);vec3 f=fract(p);f=f*f*(3.0-2.0*f);float a=hash3(i),b=hash3(i+vec3(1,0,0)),c=hash3(i+vec3(0,1,0)),d=hash3(i+vec3(1,1,0)),e=hash3(i+vec3(0,0,1)),f1=hash3(i+vec3(1,0,1)),g=hash3(i+vec3(0,1,1)),h=hash3(i+vec3(1,1,1));return mix(mix(mix(a,b,f.x),mix(c,d,f.x),f.y),mix(mix(e,f1,f.x),mix(g,h,f.x),f.y),f.z);}\n'+sh.fragmentShader).replace('#include <normal_fragment_maps>','#include <normal_fragment_maps>\nif(uBump>0.0){vec3 bp=vWp*22.0;float n0=vnoise(bp);vec3 bg=vec3(vnoise(bp+vec3(0.3,0.0,0.0))-n0,vnoise(bp+vec3(0.0,0.3,0.0))-n0,vnoise(bp+vec3(0.0,0.0,0.3))-n0);float n1=vnoise(vWp*5.0);normal=normalize(normal+bg*uBump*4.0*(0.5+n1));}').replace('#include <clipping_planes_fragment>','#include <clipping_planes_fragment>\n float dn=fract(sin(dot(floor(vViewPosition.xyz*7.0),vec3(12.9898,78.233,45.164)))*43758.5453);if(dn<uDis)discard;')
        .replace('#include <dithering_fragment>','float rimF=pow(1.0-clamp(dot(normalize(vNormal),normalize(vViewPosition)),0.0,1.0),uRimP);gl_FragColor.rgb+=uRim*rimF*uRimS*(0.75+0.25*sin(uTime*2.3+vViewPosition.y*3.0));gl_FragColor.rgb+=gl_FragColor.rgb*uPulse*(0.5+0.5*sin(uTime*3.1));if(uDis>0.0){gl_FragColor.rgb+=vec3(1.0,0.5,0.2)*smoothstep(0.0,0.12,uDis-dn+0.12)*2.0;}float vn=smoothstep(0.84,1.0,vnoise(vWp*7.0+vec3(0.0,uTime*0.12,0.0)));gl_FragColor.rgb+=uVein*vn*(0.7+0.5*sin(uTime*2.2+vWp.y*4.0));gl_FragColor.rgb=mix(gl_FragColor.rgb,vec3(1.0,0.35,0.25),uHit*0.75);\n#include <dithering_fragment>');};
    mat.needsUpdate=true;});}
function enhanceSurface(mat,wet){mat.onBeforeCompile=sh=>{sh.uniforms.uTime=SHU.time;sh.uniforms.uWet={value:wet?1.0:0.0};
  sh.fragmentShader=('uniform float uTime;uniform float uWet;\n'+sh.fragmentShader).replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\n{float pn=fract(sin(dot(floor(vUv*26.0),vec2(12.9898,78.233)))*43758.5453);float pn2=fract(sin(dot(floor(vUv*7.0)+3.0,vec2(39.3,11.7)))*24634.6);float wetSpot=smoothstep(0.55,0.9,pn2)*uWet;roughnessFactor=mix(roughnessFactor,roughnessFactor*(0.6+0.5*pn),0.5);roughnessFactor=mix(roughnessFactor,0.08+0.05*sin(uTime*1.7+pn*6.0),wetSpot);}');};mat.needsUpdate=true;}
/* ================= WORLD ================= */
const G={state:'title',map:null,scene:null,cam:null,ren:null,objs:[],objById:{},creatures:[],doors:{},lights:[],lightPool:[],props:[],docs:[],mission:null,t:0,gravity:18,stage:1,timer:0,total:0,avatars:{},pings:[],markers:[],van:null,vanZone:null,fx:{shake:0,blind:0,glitch:0},tips:{},lamps:{},flareObjs:[],rain:null,dust:null,elevator:null,hub:null,music:0,paused:false};
function mkTex(kind,rgb,rgb2){const N=512,c=document.createElement('canvas');c.width=c.height=N;const x=c.getContext('2d');x.fillStyle=rgb;x.fillRect(0,0,N,N);
  const id=x.getImageData(0,0,N,N),d=id.data;for(let i=0;i<d.length;i+=4){const n=(Math.random()-0.5)*(kind==='concrete'?40:22);d[i]+=n;d[i+1]+=n;d[i+2]+=n;}x.putImageData(id,0,0);
  /* large-scale mottling */for(let i=0;i<70;i++){const g=x.createRadialGradient(Math.random()*N,Math.random()*N,0,0,0,0);x.fillStyle='rgba(0,0,0,'+(Math.random()*0.08)+')';x.beginPath();x.arc(Math.random()*N,Math.random()*N,20+Math.random()*90,0,TAU);x.fill();}
  x.strokeStyle=rgb2||'rgba(0,0,0,0.4)';x.lineWidth=3;
  if(kind==='tiles'){for(let i=0;i<=N;i+=128){x.beginPath();x.moveTo(i,0);x.lineTo(i,N);x.moveTo(0,i);x.lineTo(N,i);x.stroke();}x.strokeStyle='rgba(255,255,255,0.06)';x.lineWidth=1;for(let i=2;i<=N;i+=128){x.beginPath();x.moveTo(i,0);x.lineTo(i,N);x.moveTo(0,i);x.lineTo(N,i);x.stroke();}}
  else if(kind==='panel'){for(let i=0;i<=N;i+=256){x.beginPath();x.moveTo(i,0);x.lineTo(i,N);x.stroke();}x.beginPath();x.moveTo(0,400);x.lineTo(N,400);x.stroke();x.fillStyle='rgba(0,0,0,0.25)';x.fillRect(0,400,N,112);for(let i=0;i<24;i++){x.fillStyle='rgba(0,0,0,0.35)';x.beginPath();x.arc(24+Math.floor(i/2)*44,(i%2?60:340),3,0,TAU);x.fill();}}
  else if(kind==='grate'){for(let i=0;i<=N;i+=64){x.beginPath();x.moveTo(i,0);x.lineTo(i,N);x.moveTo(0,i);x.lineTo(N,i);x.stroke();}}
  else if(kind==='brick'){for(let row=0;row<8;row++){const y=row*64;const off=(row%2)*64;for(let col=-1;col<5;col++){x.fillStyle='rgba(0,0,0,0.45)';x.fillRect(0,y,N,5);x.fillRect(col*128+off,y,5,64);x.fillStyle='rgba(0,0,0,'+(Math.random()*0.16)+')';x.fillRect(col*128+off+5,y+5,123,59);}}}
  else if(kind==='wood'){for(let i=0;i<8;i++){const y=i*64;x.fillStyle='rgba(0,0,0,'+(0.08+Math.random()*0.14)+')';x.fillRect(0,y,N,64);x.fillStyle='rgba(0,0,0,0.5)';x.fillRect(0,y,N,3);for(let g=0;g<6;g++){x.fillStyle='rgba(0,0,0,'+(Math.random()*0.12)+')';x.fillRect(0,y+6+g*9+Math.random()*4,N,1+Math.random()*2);}x.fillStyle='rgba(0,0,0,0.5)';x.fillRect(Math.random()*N,y,3,64);}}
  else if(kind==='stone'){for(let row=0;row<6;row++){const y=row*86;let cx=-(Math.random()*60);while(cx<N){const w=60+Math.random()*110;x.fillStyle='rgba(0,0,0,'+(0.05+Math.random()*0.2)+')';x.fillRect(cx+4,y+4,w-8,78);x.strokeStyle='rgba(0,0,0,0.6)';x.lineWidth=5;x.strokeRect(cx+2,y+2,w-4,82);x.fillStyle='rgba(255,255,255,0.05)';x.fillRect(cx+6,y+6,w-12,3);cx+=w;}}}
  else if(kind==='plaster'){for(let i=0;i<9;i++){x.strokeStyle='rgba(0,0,0,'+(0.3+Math.random()*0.4)+')';x.lineWidth=1+Math.random()*2;x.beginPath();let px=Math.random()*N,py=Math.random()*N;x.moveTo(px,py);for(let j=0;j<6;j++){px+=(Math.random()-0.5)*90;py+=(Math.random()-0.5)*90;x.lineTo(px,py);}x.stroke();}for(let i=0;i<5;i++){x.fillStyle='rgba(0,0,0,'+(0.15+Math.random()*0.2)+')';x.beginPath();x.arc(Math.random()*N,Math.random()*N,15+Math.random()*40,0,TAU);x.fill();}x.fillStyle='rgba(0,0,0,0.35)';x.fillRect(0,420,N,92);}
  else if(kind==='rust'){for(let i=0;i<=N;i+=256){x.beginPath();x.moveTo(i,0);x.lineTo(i,N);x.stroke();}for(let i=0;i<40;i++){x.fillStyle='rgba(120,50,10,'+(0.15+Math.random()*0.35)+')';x.fillRect(Math.random()*N,Math.random()*N,4+Math.random()*30,20+Math.random()*160);}for(let i=0;i<24;i++){x.fillStyle='rgba(0,0,0,0.4)';x.beginPath();x.arc(24+Math.floor(i/2)*44,(i%2?60:340),3,0,TAU);x.fill();}}
  else if(kind==='stripes'){x.fillStyle='rgba(0,0,0,0.5)';for(let i=-N;i<N*2;i+=128){x.beginPath();x.moveTo(i,0);x.lineTo(i+64,0);x.lineTo(i+64-N,N);x.lineTo(i-N,N);x.fill();}}
  for(let i=0;i<60;i++){x.fillStyle='rgba(0,0,0,'+(Math.random()*0.28)+')';x.fillRect(Math.random()*N,Math.random()*N,Math.random()*80,Math.random()*16);}
  for(let i=0;i<30;i++){x.fillStyle='rgba(255,255,255,'+(Math.random()*0.05)+')';x.fillRect(Math.random()*N,Math.random()*N,Math.random()*40,Math.random()*6);}
  const t=new THREE.CanvasTexture(c);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.anisotropy=8;return t;}
/* ---- walls v160: the texture is 2*WALL_H x WALL_H metres, top of the canvas = ceiling. Colour, normal and roughness all come from one height field. ---- */
function mkWallTex(kind,rgbHex,seed){
  const HH=S.set.gfx>=2?1024:512,W=HH*2,M=HH/WALL_H,R=mulberry(((seed|0)^0x51ed)+kind.length*7919);
  const mk=()=>{const c=document.createElement('canvas');c.width=W;c.height=HH;return c;};
  const cc=mk(),hc=mk(),x=cc.getContext('2d'),h=hc.getContext('2d');
  const B=[(rgbHex>>16)&255,(rgbHex>>8)&255,rgbHex&255],cl=v=>Math.max(0,Math.min(255,v|0));
  const tint=(f,d)=>{d=d||0;return 'rgb('+cl(B[0]*f+d)+','+cl(B[1]*f+d*0.6)+','+cl(B[2]*f)+')';};
  const g=v=>{v=cl(v);return 'rgb('+v+','+v+','+v+')';};
  /* everything is drawn on the colour canvas and the height canvas together, wrapped in x so the texture tiles along the wall */
  const box=(px,py,w,hh,c,hv)=>{for(const o of (px+w>W?[0,-W]:px<0?[0,W]:[0])){if(c){x.fillStyle=c;x.fillRect(px+o,py,w,hh);}if(hv!=null){h.fillStyle=g(hv);h.fillRect(px+o,py,w,hh);}}};
  const dot=(px,py,r,c,hv)=>{if(c){x.fillStyle=c;x.beginPath();x.arc(px,py,r,0,TAU);x.fill();}if(hv!=null){h.fillStyle=g(hv);h.beginPath();h.arc(px,py,r,0,TAU);h.fill();}};
  const mkPts=r=>{const n=14,p=[];for(let i=0;i<n;i++){const a=i/n*TAU,rr=r*(0.55+0.45*R());p.push([Math.cos(a)*rr,Math.sin(a)*rr*(0.7+R()*0.6)]);}return p;};
  const poly=(pts,px,py,s,c,hv)=>{for(const o of [0,-W,W]){if(px+o<-M||px+o>W+M)continue;for(const [ctx,st] of [[x,c],[h,hv!=null?g(hv):null]]){if(!st)continue;ctx.fillStyle=st;ctx.beginPath();pts.forEach((p,i)=>i?ctx.lineTo(px+o+p[0]*s,py+p[1]*s):ctx.moveTo(px+o+p[0]*s,py+p[1]*s));ctx.fill();}}};
  const streak=(px,py,w,len,rgb,a)=>{for(const o of [0,-W,W]){if(px+o<-w||px+o>W)continue;const gr=x.createLinearGradient(0,py,0,py+len);gr.addColorStop(0,'rgba('+rgb+','+a.toFixed(2)+')');gr.addColorStop(1,'rgba('+rgb+',0)');x.fillStyle=gr;x.fillRect(px+o,py,w,len);}};
  const crack=(px,py,len)=>{const pts=[[px,py]];let a=Math.PI/2+(R()-0.5)*0.8;const st=M*0.04;for(let d=0;d<len;d+=st){a+=(R()-0.5)*0.9;a=Math.max(0.5,Math.min(2.6,a));px+=Math.cos(a)*st;py+=Math.sin(a)*st;pts.push([px,py]);}
    for(const [ctx,s2,lw] of [[x,'rgba(14,11,9,0.75)',Math.max(1,M*0.004)],[h,g(40),Math.max(1.5,M*0.006)]]){ctx.strokeStyle=s2;ctx.lineWidth=lw;ctx.beginPath();pts.forEach((p,i)=>i?ctx.lineTo(p[0],p[1]):ctx.moveTo(p[0],p[1]));ctx.stroke();}};
  x.fillStyle=tint(1);x.fillRect(0,0,W,HH);h.fillStyle=g(165);h.fillRect(0,0,W,HH);
  let P; /* rf/rj roughness of faces/joints, k1/k2 height noise (broad/fine), m1/m2 colour noise, str normal strength */
  if(kind==='brick'){const nb=Math.round(2*WALL_H/0.225),bw=W/nb,nc=Math.round(WALL_H/0.075),bh=HH/nc,mo=Math.max(2,M*0.011);
    x.fillStyle='rgb(112,106,98)';x.fillRect(0,0,W,HH);h.fillStyle=g(78);h.fillRect(0,0,W,HH);
    for(let r=0;r<nc;r++)for(let c=0;c<nb;c++){const f=0.74+R()*0.44,burnt=R()<0.07;box((c+(r%2)*0.5)*bw+mo/2,r*bh+mo/2,bw-mo,bh-mo,tint(burnt?f*0.55:f,R()*16-8),158+R()*46);}
    for(let i=0;i<10;i++)streak(R()*W,R()*HH*0.5,M*(0.1+R()*0.3),M*(0.3+R()*0.8),'200,196,184',0.05+R()*0.1);/* efflorescence */
    P={rf:0.88,rj:1,k1:0.05,k2:0.10,m1:0.22,m2:0.16,str:5,metal:0};}
  else if(kind==='tiles'){const nt=Math.round(2*WALL_H/0.15),ts=W/nt,nr=Math.round(WALL_H/0.15),th=HH/nr,gr=Math.max(1.5,M*0.006),top=Math.round(0.6/0.15),band=nr-Math.round(1.5/0.15);
    x.fillStyle='rgb(74,70,62)';x.fillRect(0,0,W,HH);h.fillStyle=g(95);h.fillRect(0,0,W,HH);
    box(0,0,W,top*th,tint(1.15,18),128);/* painted plaster above the tiling */
    for(let r=top;r<nr;r++)for(let c=0;c<nt;c++){if(R()<0.012){box(c*ts,r*th,ts,th,'rgb(58,54,48)',100);continue;}/* a tile has fallen off */
      const f=(r===band?0.5:r===top?0.62:1.08)+R()*0.07;box(c*ts+gr/2,r*th+gr/2,ts-gr,th-gr,tint(f*0.96),176);box(c*ts+gr/2+1.5,r*th+gr/2+1.5,ts-gr-3,th-gr-3,tint(f),200+R()*10);}
    for(let i=0;i<5;i++)crack(W*(0.05+R()*0.9),top*th+R()*HH*0.4,M*(0.3+R()*0.9));
    P={rf:0.16,rj:0.95,k1:0.012,k2:0.012,m1:0.10,m2:0.03,str:4,metal:0};}
  else if(kind==='panel'){const np=Math.round(2*WALL_H/0.85),pw=W/np,jo=Math.max(2,M*0.008),kick=HH-1.05*M;
    x.fillStyle='rgb(22,22,24)';x.fillRect(0,0,W,HH);h.fillStyle=g(60);h.fillRect(0,0,W,HH);
    for(let c=0;c<np;c++){const f=0.95+R()*0.12;box(c*pw+jo/2,jo/2,pw-jo,kick-jo,tint(f),170);box(c*pw+jo/2,kick+jo/2,pw-jo,HH-kick-jo,tint(f*0.74),166);
      for(const [fx,fy] of [[0.07,0.03],[0.93,0.03],[0.07,0.6],[0.93,0.6],[0.07,0.96],[0.93,0.96]]){const sx=c*pw+fx*pw,sy=fy*HH,r=Math.max(2,M*0.008);dot(sx+1,sy+1,r*1.5,'rgba(0,0,0,0.55)',null);dot(sx,sy,r,tint(1.3,20),225);}}
    box(0,HH-0.92*M,W,M*0.09,tint(0.5),215);box(0,HH-0.92*M,W,M*0.012,tint(0.8),235);/* rub rail */
    for(let i=0;i<70;i++){x.fillStyle='rgba(0,0,0,'+(0.04+R()*0.12).toFixed(2)+')';x.fillRect(R()*W,HH-(0.15+R()*1.0)*M,M*(0.05+R()*0.5),1+R()*2);}
    P={rf:0.45,rj:0.9,k1:0.012,k2:0.02,m1:0.10,m2:0.04,str:4,metal:0.3};}
  else if(kind==='plaster'||kind==='stripes'){const dado=HH-1.15*M;
    if(kind==='stripes'){const ns=Math.round(WALL_H/0.42)*2,sw=W/ns;for(let i=0;i<ns;i+=2)box(i*sw,0,sw,HH,'rgb(196,184,160)',null);}
    else{box(0,dado,W,HH-dado,tint(0.68,-4),null);box(0,dado-M*0.012,W,M*0.024,tint(0.4),null);}/* two-tone paint with a line */
    for(let i=0;i<(kind==='stripes'?16:22);i++){const py=R()<0.5?R()*R()*HH*0.5:HH-R()*R()*HH*0.45,px=R()*W,pts=mkPts(M*(0.03+R()*R()*0.2));
      poly(pts,px,py,1.1,tint(0.5),196);poly(pts,px,py,1,'rgb('+(150+R()*30|0)+','+(142+R()*26|0)+','+(126+R()*22|0)+')',120);}/* paint peeled back to bare plaster, edges curled */
    for(let i=0;i<7;i++)crack(W*(0.05+R()*0.9),R()<0.6?0:R()*HH*0.5,M*(0.5+R()*1.6));
    P={rf:0.82,rj:1,k1:0.035,k2:0.05,m1:0.2,m2:0.07,str:3.5,metal:0};}
  else if(kind==='concrete'){const nx=4,pw=W/nx,ny=3,ph=HH/ny;
    for(let i=0;i<nx;i++)for(let j=0;j<ny;j++)box(i*pw,j*ph,pw,ph,tint(0.9+R()*0.2),160+R()*8);/* formwork panels */
    for(let i=0;i<nx;i++){box(i*pw-1,0,2.5,HH,tint(0.6),195);box(i*pw+1.5,0,1.5,HH,tint(0.5),120);}
    for(let j=1;j<ny;j++)box(0,j*ph-1,W,2.5,tint(0.6),195);
    for(let i=0;i<nx;i++)for(let j=0;j<ny;j++)for(const fx of [0.25,0.75])for(const fy of [0.25,0.75]){const sx=(i+fx)*pw,sy=(j+fy)*ph,r=M*0.014;if(R()<0.5)streak(sx-r,sy,r*2,M*(0.2+R()*0.8),R()<0.35?'110,62,24':'0,0,0',0.25);dot(sx,sy,r*1.5,tint(0.7),150);dot(sx,sy,r,'rgb(18,17,16)',30);}/* tie holes */
    for(let i=0;i<500;i++)dot(R()*W,R()*HH,0.6+R()*R()*M*0.007,'rgba(0,0,0,0.5)',70);/* bug holes */
    for(let i=0;i<4;i++)crack(W*(0.05+R()*0.9),R()<0.5?0:R()*HH*0.4,M*(0.8+R()*1.8));
    P={rf:0.9,rj:0.95,k1:0.03,k2:0.07,m1:0.26,m2:0.12,str:4.5,metal:0};}
  else if(kind==='rust'){const np=6,pw=W/np,lap=HH*0.5;
    for(let c=0;c<np;c++){const f=0.92+R()*0.16;box(c*pw,0,pw,lap,tint(f),176);box(c*pw,lap,pw,HH-lap,tint(f*0.94),160);}/* steel plates, upper lapped over lower */
    for(let c=0;c<np;c++)box(c*pw-1.5,0,3,HH,'rgb(20,16,13)',70);
    box(0,lap,W,3,'rgb(18,14,12)',90);
    for(let i=0;i<70;i++){const px=R()<0.5?Math.round(R()*np)*pw+(R()-0.5)*M*0.3:R()*W,py=R()<0.6?HH-R()*R()*HH*0.5:R()*HH;poly(mkPts(M*(0.03+R()*R()*0.22)),px,py,1,'rgba('+(105+R()*50|0)+','+(48+R()*26|0)+','+(18+R()*14|0)+','+(0.45+R()*0.5).toFixed(2)+')',140+R()*20);}
    const rv=(sx,sy)=>{const r=Math.max(2,M*0.011);if(R()<0.4)streak(sx-r,sy,r*2,M*(0.15+R()*0.7),'120,60,20',0.35);dot(sx+1,sy+1.5,r*1.3,'rgba(0,0,0,0.5)',null);dot(sx,sy,r,tint(1.1,10),240);};
    for(let c=0;c<np;c++)for(let yy=M*0.06;yy<HH;yy+=M*0.12){rv(c*pw+M*0.035,yy);rv(c*pw+pw-M*0.035,yy);}
    for(let xx=M*0.06;xx<W;xx+=M*0.12)rv(xx,lap+M*0.04);
    P={rf:0.6,rj:0.95,k1:0.03,k2:0.06,m1:0.22,m2:0.1,str:4.5,metal:0.4};}
  else if(kind==='stone'){x.fillStyle='rgb(40,37,33)';x.fillRect(0,0,W,HH);h.fillStyle=g(50);h.fillRect(0,0,W,HH);let y=0;const mo=Math.max(3,M*0.018);
    while(y<HH-1){let rh=M*(0.2+R()*0.16);if(HH-y-rh<M*0.14)rh=HH-y;const ws=[];let tot=0;while(tot<W){const w=M*(0.26+R()*0.42);ws.push(w);tot+=w;}const sc=W/tot;let px=R()*M*0.2;
      for(const w0 of ws){const w=w0*sc,f=0.7+R()*0.48,d=R()*14-7;box(px+mo/2,y+mo/2,w-mo,rh-mo,tint(f*0.8,d),140);box(px+mo/2+M*0.012,y+mo/2+M*0.012,w-mo-M*0.024,rh-mo-M*0.024,tint(f*0.93,d),182);box(px+mo/2+M*0.03,y+mo/2+M*0.03,w-mo-M*0.06,rh-mo-M*0.06,tint(f,d),206+R()*30);px+=w;}y+=rh;}
    for(let i=0;i<260;i++){x.fillStyle='rgba('+(30+R()*30|0)+','+(52+R()*40|0)+','+(22+R()*18|0)+','+(0.1+R()*0.3).toFixed(2)+')';const s=1+R()*M*0.02;x.fillRect(R()*W,HH-R()*R()*0.9*M,s,s);}/* moss low down */
    P={rf:0.92,rj:1,k1:0.09,k2:0.12,m1:0.24,m2:0.14,str:5.5,metal:0};}
  else if(kind==='wood'){const nb=Math.round(2*WALL_H/0.115),bw=W/nb,rail=HH-1.0*M,gv=Math.max(2,M*0.008);
    for(let c=0;c<nb;c++){const f=0.74+R()*0.4,d=R()*12-6;box(c*bw,0,bw,HH,tint(f,d),172+R()*14);
      for(let k=0;k<7;k++){x.fillStyle='rgba(0,0,0,'+(0.05+R()*0.12).toFixed(2)+')';x.fillRect(c*bw+R()*bw,0,1+R()*1.5,HH);}/* grain */
      if(R()<0.35){const kx=c*bw+bw*(0.3+R()*0.4),ky=R()*HH;x.fillStyle='rgba(20,12,6,0.6)';x.beginPath();x.ellipse(kx,ky,bw*0.18,bw*0.3,0,0,TAU);x.fill();dot(kx,ky,bw*0.14,null,150);}
      box(c*bw-1,0,gv,HH,'rgb(16,12,9)',70);box(c*bw+gv-1,0,1.5,HH,tint(f*1.15,d),200);}
    box(0,rail,W,M*0.07,tint(0.6),236);box(0,rail,W,M*0.012,tint(0.95),250);box(0,rail+M*0.07,W,M*0.02,'rgba(0,0,0,0.45)',null);/* dado rail */
    P={rf:0.7,rj:0.95,k1:0.02,k2:0.05,m1:0.16,m2:0.1,str:4,metal:0};}
  else{/* painted concrete block: the default institutional wall */const nb=Math.round(2*WALL_H/0.4),bw=W/nb,nc=Math.round(WALL_H/0.2),bh=HH/nc,mo=Math.max(2,M*0.012),dado=HH-1.25*M;
    box(0,0,W,dado,tint(0.86),118);box(0,dado,W,HH-dado,tint(0.52),118);
    for(let r=0;r<nc;r++)for(let c=0;c<nb;c++){const low=(r+0.5)*bh>dado;box((c+(r%2)*0.5)*bw+mo/2,r*bh+mo/2,bw-mo,bh-mo,low?tint(0.64+R()*0.05,-6):tint(1.06+R()*0.06,8),166+R()*10);}
    box(0,dado-M*0.02,W,M*0.04,tint(0.4),null);
    for(let i=0;i<30;i++)poly(mkPts(M*(0.008+R()*R()*0.05)),R()*W,HH-R()*1.6*M,1,'rgb('+(112+R()*26|0)+','+(110+R()*24|0)+','+(104+R()*22|0)+')',150);/* chipped paint */
    P={rf:0.62,rj:0.8,k1:0.03,k2:0.09,m1:0.14,m2:0.08,str:4,metal:0};}
  /* age: damp and dirt gather at the floor and under the ceiling, and run down from the top */
  let gr=x.createLinearGradient(0,HH-0.55*M,0,HH);gr.addColorStop(0,'rgba(8,7,5,0)');gr.addColorStop(1,'rgba(8,7,5,0.5)');x.fillStyle=gr;x.fillRect(0,HH-0.55*M,W,0.55*M);
  gr=x.createLinearGradient(0,0,0,0.3*M);gr.addColorStop(0,'rgba(6,6,5,0.42)');gr.addColorStop(1,'rgba(6,6,5,0)');x.fillStyle=gr;x.fillRect(0,0,W,0.3*M);
  for(let i=0;i<34;i++)streak(R()*W,0,M*(0.02+R()*R()*0.25),M*(0.3+R()*2.2),R()<0.3?'70,50,20':'10,9,7',0.06+R()*0.16);
  for(let i=0;i<500;i++){x.fillStyle='rgba(10,9,7,'+(R()*0.3).toFixed(2)+')';const s=1+R()*M*0.012;x.fillRect(R()*W,HH-R()*R()*0.5*M,s,s);}
  const out=bakeSurf(cc,hc,P,R,false);out.dep=({brick:0.03,stone:0.06,tiles:0.012,panel:0.02,plaster:0.014,stripes:0.014,concrete:0.018,rust:0.02,wood:0.022})[kind]||0.025;return out;}
/* ---- props v180: surface detail by material class ---- */
function detailTex(){if(detailTex.t)return detailTex.t;const N=256,c=document.createElement('canvas');c.width=c.height=N;const x=c.getContext('2d'),id=x.createImageData(N,N),d=id.data,R=mulberry(977);
  const lat=(px,py)=>{const a=new Float32Array(px*py);for(let i=0;i<a.length;i++)a[i]=R();return (u,v)=>{u*=px;v*=py;const x0=Math.floor(u),y0=Math.floor(v);let fx=u-x0,fy=v-y0;fx=fx*fx*(3-2*fx);fy=fy*fy*(3-2*fy);const xa=x0%px,xb=(x0+1)%px,ya=(y0%py)*px,yb=((y0+1)%py)*px;return (a[ya+xa]*(1-fx)+a[ya+xb]*fx)*(1-fy)+(a[yb+xa]*(1-fx)+a[yb+xb]*fx)*fy;};};
  const g1=lat(96,96),g2=lat(40,40),s1=lat(5,128),s2=lat(9,64),s3=lat(3,24),b1=lat(3,3),b2=lat(7,7),b3=lat(16,16);
  /* R = fine grain, G = streaks running along u, B = broad blotches; all tile */
  for(let j=0,i=0;j<N;j++)for(let k=0;k<N;k++,i+=4){const u=k/N,v=j/N;d[i]=255*(0.45*g1(u,v)+0.25*g2(u,v)+0.3*R());d[i+1]=255*(0.5*s1(u,v)+0.3*s2(u,v)+0.2*s3(u,v));d[i+2]=255*(0.5*b1(u,v)+0.3*b2(u,v)+0.2*b3(u,v));d[i+3]=255;}
  x.putImageData(id,0,0);const t=new THREE.CanvasTexture(c);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.anisotropy=4;return detailTex.t=t;}
/* [name test, colour amount, roughness amount, relief in metres, repeats per metre, stretch u, stretch v, streak share, blotch share, rust] */
const PROP_DET=[[/rust/,0.30,0.25,0.004,2.2,1,1,0.2,0.5,1],
  [/wood|cork|jute|straw|canvas|paper|folder|linen/,0.34,0.22,0.003,1.3,0.6,4.0,0.85,0.15,0],
  [/metal|chrome|brass|tin|gold|copper|bronze|steel|k_trim|camgrey|kx_cab/,0.16,0.40,0.0015,3.0,0.5,6.0,0.7,0.25,0],
  [/cloth|blanket|cushion|coat|fab_|ticking|pall|leather|rubber|vinyl|dollhair/,0.22,0.15,0.004,14.0,1,1,0.0,0.2,0],
  [/conc|stone|bone|marble|rock|slate|chalk|salt|k_wall|k_floor|k_ceil|epoxy/,0.26,0.25,0.004,2.4,1,1,0.1,0.45,0],
  [/./,0.14,0.28,0.0015,2.6,1,1,0.3,0.4,0]];
const PROP_SKIP=/glass|water|fluid|screen|tube|lamp|emit|led|light|lens|crystal|lava|blood|wet|stain|dirt|dust|leaf|smear|grime|exit|marquee|mirror|cryo|vein|reagent|specimen|amber|sample|mouth/;
function propDetail(mat){if(!mat||!mat.isMeshStandardMaterial||mat.userData.det||S.set.gfx<1)return;mat.userData.det=1;if(mat.metalness>0.5)mat.envMapIntensity=1.5;
  if(mat.transparent||PROP_SKIP.test(mat.name)||(mat.emissive&&mat.emissiveIntensity>0&&mat.emissive.getHex()!==0))return;
  const c=PROP_DET.find(r=>r[0].test(mat.name));
  mat.customProgramCacheKey=()=>'propdet';
  mat.onBeforeCompile=sh=>{sh.uniforms.uDetTex={value:detailTex()};sh.uniforms.uDet={value:new THREE.Vector4(c[1],c[2],c[3],c[4])};sh.uniforms.uDet2={value:new THREE.Vector4(c[7],c[8],c[9],0.5)};sh.uniforms.uAni={value:new THREE.Vector2(c[5],c[6])};
    sh.vertexShader='varying vec3 vObjP;varying vec3 vObjN;varying float vUpN;\n'+sh.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n{vObjP=position;vObjN=normal;vec3 wnD=normal;\n#ifdef USE_INSTANCING\nwnD=mat3(instanceMatrix)*wnD;\n#endif\nvUpN=normalize(mat3(modelMatrix)*wnD).y;}');
    sh.fragmentShader=('uniform sampler2D uDetTex;uniform vec4 uDet;uniform vec4 uDet2;uniform vec2 uAni;varying vec3 vObjP;varying vec3 vObjN;varying float vUpN;float dH=0.5;float dDust=0.0;\n'+sh.fragmentShader)
      .replace('#include <color_fragment>','#include <color_fragment>\n{vec3 dW=pow(abs(vObjN),vec3(4.0));dW/=dW.x+dW.y+dW.z+0.0001;vec3 dP=vObjP*uDet.w;vec3 dT=texture2D(uDetTex,dP.zy*uAni).rgb*dW.x+texture2D(uDetTex,dP.xz*uAni).rgb*dW.y+texture2D(uDetTex,dP.xy*uAni).rgb*dW.z;'+
        'dH=mix(mix(dT.r,dT.g,uDet2.x),dT.b,uDet2.y);diffuseColor.rgb*=1.0+(dH-0.5)*uDet.x*2.0;diffuseColor.rgb*=1.0-0.3*uDet2.y*smoothstep(0.5,0.8,dT.b);'+
        'diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*vec3(1.3,0.72,0.45),uDet2.z*smoothstep(0.35,0.7,dT.b)*0.7);'+
        'dDust=smoothstep(0.55,0.92,vUpN)*uDet2.w*(0.45+dT.b);float dL=dot(diffuseColor.rgb,vec3(0.3,0.5,0.2));diffuseColor.rgb=mix(diffuseColor.rgb,vec3(dL*1.1+0.03),dDust*0.55);}')
      .replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nroughnessFactor=clamp(roughnessFactor+(dH-0.5)*uDet.y*2.0+dDust*0.35,0.06,1.0);')
      .replace('#include <normal_fragment_maps>','#include <normal_fragment_maps>\n{vec3 sX=dFdx(-vViewPosition);vec3 sY=dFdy(-vViewPosition);vec3 dR1=cross(sY,normal);vec3 dR2=cross(normal,sX);float fD=dot(sX,dR1)*(float(gl_FrontFacing)*2.0-1.0);vec2 dHd=vec2(dFdx(dH),dFdy(dH))*uDet.z*(1.0-dDust*0.6);normal=normalize(abs(fD)*normal-sign(fD)*(dHd.x*dR1+dHd.y*dR2));}');};
  mat.needsUpdate=true;}
/* ---- surfaces v170 ---- */
const FLOOR_S=4;/* metres covered by one floor/ceiling texture */
/* shared pixel pass: noise into colour and height, roughness from the height, normal map from the finished height.
   Roughness texture: R = height (for parallax), G = roughness, B = puddle mask. */
function bakeSurf(cc,hc,P,R,wrapY){const W=cc.width,HH=cc.height,x=cc.getContext('2d'),h=hc.getContext('2d'),ar=W/HH;
  const mk=()=>{const c=document.createElement('canvas');c.width=W;c.height=HH;return c;};
  const ci=x.getImageData(0,0,W,HH),cd=ci.data,hd=h.getImageData(0,0,W,HH).data,Hf=new Float32Array(W*HH),rc=mk(),rx=rc.getContext('2d'),ri=rx.createImageData(W,HH),rdt=ri.data;
  /* value noise, periodic in x (and in y when the texture tiles both ways) */
  const lat=(px,py)=>{const a=new Float32Array(px*(py+1));for(let i=0;i<px*py;i++)a[i]=R();for(let i=0;i<px;i++)a[px*py+i]=wrapY?a[i]:R();return (u,v)=>{u*=px;v*=py;const x0=Math.floor(u),y0=Math.floor(v);let fx=u-x0,fy=v-y0;fx=fx*fx*(3-2*fx);fy=fy*fy*(3-2*fy);const xa=x0%px,xb=(x0+1)%px,r0=y0*px,r1=r0+px;return (a[r0+xa]*(1-fx)+a[r0+xb]*fx)*(1-fy)+(a[r1+xa]*(1-fx)+a[r1+xb]*fx)*fy;};};
  const L0=lat(3*ar,3),L1=lat(7*ar,7),L2=lat(18*ar,18),F0=lat(64*ar,64),F1=lat(160*ar,160);
  for(let j=0,i=0;j<HH;j++){const v=j/HH;for(let k=0;k<W;k++,i++){const u=k/W,n1=L0(u,v)*0.5+L1(u,v)*0.3+L2(u,v)*0.2-0.5,n2=F0(u,v)*0.6+F1(u,v)*0.4-0.5,n3=R()-0.5,h0=hd[i*4];
    let t=(h0-105)/65;t=t<0?0:t>1?1:t;t=t*t*(3-2*t);
    const hh=h0/255+n1*P.k1+n2*P.k2+n3*P.k2*0.25;Hf[i]=hh;
    rdt[i*4]=hh*255;rdt[i*4+1]=255*Math.max(0.04,Math.min(1,P.rj+(P.rf-P.rj)*t+n1*0.3+n2*0.12));rdt[i*4+2]=P.pud?(n1-0.05)*2600:0;rdt[i*4+3]=255;
    const m=1+n1*P.m1*2+n2*P.m2+n3*P.m2*0.6;cd[i*4]*=m;cd[i*4+1]*=m;cd[i*4+2]*=m;}}
  const nc=mk(),nx=nc.getContext('2d'),ni=nx.createImageData(W,HH),nd=ni.data,s=P.str,T2=W*HH;
  for(let j=0,i=0;j<HH;j++){const ju=j>0?-W:(wrapY?T2-W:0),jd=j<HH-1?W:(wrapY?W-T2:0);for(let k=0;k<W;k++,i++){const dx=(Hf[k<W-1?i+1:i+1-W]-Hf[k>0?i-1:i-1+W])*s,dy=(Hf[i+jd]-Hf[i+ju])*s,il=1/Math.sqrt(dx*dx+dy*dy+1);nd[i*4]=(-dx*il*0.5+0.5)*255;nd[i*4+1]=(dy*il*0.5+0.5)*255;nd[i*4+2]=(il*0.5+0.5)*255;nd[i*4+3]=255;}}
  x.putImageData(ci,0,0);rx.putImageData(ri,0,0);nx.putImageData(ni,0,0);
  const T=c=>{const t=new THREE.CanvasTexture(c);t.wrapS=THREE.RepeatWrapping;t.wrapT=wrapY?THREE.RepeatWrapping:THREE.ClampToEdgeWrapping;t.anisotropy=8;return t;};
  return {map:T(cc),normalMap:T(nc),roughnessMap:T(rc),metal:P.metal,dep:P.dep||0.02};}
function disposeSurf(t){if(t)for(const k of ['map','normalMap','roughnessMap'])t[k].dispose();}
/* floor (or ceiling) texture: FLOOR_S x FLOOR_S metres, tiles in both directions */
function mkFloorTex(kind,rgbHex,seed,ceil){
  const N=S.set.gfx>=2?1024:512,M=N/FLOOR_S,R=mulberry(((seed|0)^(ceil?0x77a1:0x3c9f))+kind.length*104729);
  const mk=()=>{const c=document.createElement('canvas');c.width=c.height=N;return c;};
  const cc=mk(),hc=mk(),x=cc.getContext('2d'),h=hc.getContext('2d');
  const B=[(rgbHex>>16)&255,(rgbHex>>8)&255,rgbHex&255],cl=v=>Math.max(0,Math.min(255,v|0));
  const tint=(f,d)=>{d=d||0;return 'rgb('+cl(B[0]*f+d)+','+cl(B[1]*f+d*0.6)+','+cl(B[2]*f)+')';};
  const g=v=>{v=cl(v);return 'rgb('+v+','+v+','+v+')';};
  const wrap=(px,py,w,hh,fn)=>{for(const ox of (px+w>N?[0,-N]:px<0?[0,N]:[0]))for(const oy of (py+hh>N?[0,-N]:py<0?[0,N]:[0]))fn(px+ox,py+oy);};
  const box=(px,py,w,hh,c,hv)=>wrap(px,py,w,hh,(a,b)=>{if(c){x.fillStyle=c;x.fillRect(a,b,w,hh);}if(hv!=null){h.fillStyle=g(hv);h.fillRect(a,b,w,hh);}});
  const soft=(px,py,r,rgb,a)=>wrap(px-r,py-r,r*2,r*2,(ax,ay)=>{const gr=x.createRadialGradient(ax+r,ay+r,0,ax+r,ay+r,r);gr.addColorStop(0,'rgba('+rgb+','+a.toFixed(2)+')');gr.addColorStop(1,'rgba('+rgb+',0)');x.fillStyle=gr;x.fillRect(ax,ay,r*2,r*2);});
  const dot=(px,py,r,c,hv)=>wrap(px-r,py-r,r*2,r*2,(ax,ay)=>{if(c){x.fillStyle=c;x.beginPath();x.arc(ax+r,ay+r,r,0,TAU);x.fill();}if(hv!=null){h.fillStyle=g(hv);h.beginPath();h.arc(ax+r,ay+r,r,0,TAU);h.fill();}});
  const line=(pts,c,hv,lw)=>{for(const ox of [0,-N,N])for(const oy of [0,-N,N])for(const [ctx,st,w2] of [[x,c,lw],[h,hv!=null?g(hv):null,lw*1.5]]){if(!st)continue;ctx.strokeStyle=st;ctx.lineWidth=w2;ctx.beginPath();pts.forEach((p,i)=>i?ctx.lineTo(p[0]+ox,p[1]+oy):ctx.moveTo(p[0]+ox,p[1]+oy));ctx.stroke();}};
  const crack=(px,py,len)=>{const pts=[[px,py]];let a=R()*TAU;const st=M*0.04;for(let d=0;d<len;d+=st){a+=(R()-0.5)*0.9;px+=Math.cos(a)*st;py+=Math.sin(a)*st;pts.push([px,py]);}line(pts,'rgba(12,10,8,0.75)',40,Math.max(1,M*0.004));};
  /* one row of random-length pieces that exactly fills the width; calls fn(x0,len) */
  const run=(lo,hi,fn)=>{const ls=[];let tot=0;while(tot<N){const l=M*(lo+R()*(hi-lo));ls.push(l);tot+=l;}const sc=N/tot;let px=R()*N;for(const l of ls){fn(px%N,l*sc);px+=l*sc;}};
  x.fillStyle=tint(1);x.fillRect(0,0,N,N);h.fillStyle=g(170);h.fillRect(0,0,N,N);
  let P;
  if(ceil){/* board-formed concrete: the grain and joints of the planks it was poured against */const nb=Math.round(FLOOR_S/0.2),bh=N/nb;
    for(let r=0;r<nb;r++){box(0,r*bh,N,bh,tint(0.85+R()*0.22),158+R()*28);box(0,r*bh,N,Math.max(1.5,M*0.004),tint(0.5),118);for(let k=0;k<4;k++)box(0,r*bh+R()*bh,N,1+R(),'rgba(0,0,0,'+(0.04+R()*0.08).toFixed(2)+')',null);}
    for(let i=0;i<9;i++)soft(R()*N,R()*N,M*(0.15+R()*0.6),'60,44,20',0.12+R()*0.2);/* water stains */
    for(let i=0;i<3;i++)crack(R()*N,R()*N,M*(0.6+R()*1.8));
    for(let i=0;i<200;i++)dot(R()*N,R()*N,0.6+R()*R()*M*0.006,'rgba(0,0,0,0.45)',80);
    P={rf:0.95,rj:1,k1:0.03,k2:0.06,m1:0.22,m2:0.1,str:4,metal:0,dep:0.012};}
  else if(kind==='tiles'){const nt=Math.round(FLOOR_S/0.4),ts=N/nt,gr=Math.max(1.5,M*0.006);
    x.fillStyle='rgb(46,43,38)';x.fillRect(0,0,N,N);h.fillStyle=g(92);h.fillRect(0,0,N,N);
    for(let r=0;r<nt;r++)for(let c=0;c<nt;c++){if(R()<0.012){box(c*ts,r*ts,ts,ts,'rgb(40,37,33)',104);continue;}
      const f=((r+c)%2?0.8:1.06)+R()*0.07;box(c*ts+gr/2,r*ts+gr/2,ts-gr,ts-gr,tint(f*0.95),178);box(c*ts+gr/2+1.5,r*ts+gr/2+1.5,ts-gr-3,ts-gr-3,tint(f),198+R()*8);
      if(R()<0.07){const a=[c*ts+R()*ts,r*ts+gr],b=[c*ts+R()*ts,r*ts+ts-gr],m=[(a[0]+b[0])/2+(R()-0.5)*ts*0.3,r*ts+ts*(0.3+R()*0.4)];line([a,m,b],'rgba(14,12,10,0.7)',60,Math.max(1,M*0.004));}}
    P={rf:0.3,rj:0.92,k1:0.012,k2:0.015,m1:0.12,m2:0.04,str:4,metal:0,dep:0.008};}
  else if(kind==='wood'){const nr=Math.round(FLOOR_S/0.125),ph=N/nr,gp=Math.max(1.5,M*0.005);
    x.fillStyle='rgb(14,10,7)';x.fillRect(0,0,N,N);h.fillStyle=g(70);h.fillRect(0,0,N,N);
    for(let r=0;r<nr;r++)run(0.7,2.2,(px,l)=>{const f=0.72+R()*0.42,d=R()*14-7;box(px+gp/2,r*ph+gp/2,l-gp,ph-gp,tint(f,d),176+R()*16);
      for(let k=0;k<5;k++)box(px+gp,r*ph+gp/2+R()*(ph-gp-2),l-gp*2,1+R(),'rgba(0,0,0,'+(0.05+R()*0.1).toFixed(2)+')',null);
      if(R()<0.2)dot(px+l*(0.2+R()*0.6),r*ph+ph/2,ph*0.22,'rgba(22,13,7,0.6)',150);});
    P={rf:0.5,rj:0.9,k1:0.02,k2:0.035,m1:0.14,m2:0.08,str:3.5,metal:0,dep:0.008};}
  else if(kind==='grate'){const pit=M*0.04,bw=Math.max(2,M*0.008),cross=M*0.1,cw=Math.max(2,M*0.008),pan=N/4;
    x.fillStyle='rgb(5,5,6)';x.fillRect(0,0,N,N);h.fillStyle=g(0);h.fillRect(0,0,N,N);
    for(let xx=0;xx<N-1;xx+=cross)box(xx,0,cw,N,tint(0.8),205);/* cross rods */
    for(let yy=0;yy<N-1;yy+=pit)box(0,yy,N,bw,tint(1+R()*0.2),236);/* bearing bars */
    for(let i=0;i<4;i++){box(i*pan-M*0.015,0,M*0.03,N,tint(0.78),250);box(0,i*pan-M*0.015,N,M*0.03,tint(0.78),250);}/* panel frames */
    for(let i=0;i<14;i++)soft(R()*N,R()*N,M*(0.1+R()*0.4),'110,55,20',0.12+R()*0.2);
    P={rf:0.42,rj:1,k1:0,k2:0.01,m1:0.12,m2:0.06,str:4,metal:0.75,dep:0.04};}
  else if(kind==='stone'){const mo=Math.max(3,M*0.014);x.fillStyle='rgb(30,28,25)';x.fillRect(0,0,N,N);h.fillStyle=g(55);h.fillRect(0,0,N,N);
    const hs=[];let tot=0;while(tot<N){const r=M*(0.38+R()*0.3);hs.push(r);tot+=r;}let y=0;
    for(const r0 of hs){const rh=r0*N/tot;run(0.4,0.95,(px,w)=>{const f=0.72+R()*0.44,d=R()*14-7;box(px+mo/2,y+mo/2,w-mo,rh-mo,tint(f*0.8,d),142);box(px+mo/2+M*0.01,y+mo/2+M*0.01,w-mo-M*0.02,rh-mo-M*0.02,tint(f*0.93,d),184);box(px+mo/2+M*0.025,y+mo/2+M*0.025,w-mo-M*0.05,rh-mo-M*0.05,tint(f,d),206+R()*26);});y+=rh;}
    P={rf:0.8,rj:1,k1:0.07,k2:0.09,m1:0.22,m2:0.12,str:5,metal:0,dep:0.03};}
  else{/* poured concrete slab with saw-cut joints */
    for(const j of [0,N/2]){box(j-M*0.004,0,M*0.008,N,'rgb(20,19,18)',60);box(0,j-M*0.004,N,M*0.008,'rgb(20,19,18)',60);}
    for(let i=0;i<14;i++)soft(R()*N,R()*N,M*(0.1+R()*0.5),'8,7,6',0.1+R()*0.25);/* oil and damp */
    for(let i=0;i<5;i++)crack(R()*N,R()*N,M*(0.6+R()*2));
    for(let i=0;i<350;i++)dot(R()*N,R()*N,0.6+R()*R()*M*0.008,'rgba(0,0,0,0.45)',80);
    P={rf:0.78,rj:0.95,k1:0.035,k2:0.06,m1:0.24,m2:0.12,str:4,metal:0,dep:0.012};}
  if(!ceil){/* trodden-in dirt, scuffs */P.pud=1;
    for(let i=0;i<8;i++)soft(R()*N,R()*N,M*(0.2+R()*0.6),'6,5,4',0.08+R()*0.14);
    for(let i=0;i<600;i++){x.fillStyle='rgba(8,7,6,'+(R()*0.3).toFixed(2)+')';const s=1+R()*M*0.012;x.fillRect(R()*N,R()*N,s,s);}
    for(let i=0;i<40;i++){const px=R()*N,py=R()*N,a=R()*TAU,l=M*(0.05+R()*0.3);line([[px,py],[px+Math.cos(a)*l,py+Math.sin(a)*l]],'rgba(0,0,0,'+(0.05+R()*0.12).toFixed(2)+')',null,1+R()*2);}}
  return bakeSurf(cc,hc,P,R,true);}
/* world-space UVs (never stretched, continuous across pieces), parallax occlusion for real depth, puddles on wet sites.
   o: {wall:bool, su, sv: metres per texture repeat, dep: relief depth in metres, wet:bool} */
function enhanceSurf(mat,o){const steps=S.set.gfx>=3?16:S.set.gfx>=2?10:0;mat.extensions={shaderTextureLOD:true};mat.customProgramCacheKey=()=>'surf'+(o.wall?'w':'f')+o.su+'_'+steps;/* wall and floor shaders differ: never share a program */
  mat.onBeforeCompile=sh=>{sh.uniforms.uWet={value:o.wet?1:0};sh.uniforms.uPom={value:new THREE.Vector2(o.dep/o.su,o.dep/o.sv)};
    sh.vertexShader='varying vec3 vViewTS;\n'+sh.vertexShader.replace('#include <uv_vertex>','#include <uv_vertex>\n{vec4 wpU=vec4(position,1.0);vec3 nU=normal;\n#ifdef USE_INSTANCING\nwpU=instanceMatrix*wpU;nU=mat3(instanceMatrix)*nU;\n#endif\nwpU=modelMatrix*wpU;nU=normalize(mat3(modelMatrix)*nU);vec3 tU;vec3 bU;'+
      (o.wall?'tU=vec3(abs(nU.z),0.0,abs(nU.x));bU=vec3(0.0,1.0,0.0);if(abs(nU.y)<0.5)vUv.x=dot(wpU.xyz,tU)/'+o.su.toFixed(3)+';':'tU=vec3(1.0,0.0,0.0);bU=vec3(0.0,0.0,1.0);vUv=wpU.xz/'+o.su.toFixed(3)+';')+
      'vec3 vdU=cameraPosition-wpU.xyz;vViewTS=vec3(dot(vdU,tU),dot(vdU,bU),dot(vdU,nU));}');
    const C=THREE.ShaderChunk,pu=s=>s.replace(/vUv/g,'pUv');
    const pom=steps?'{vec3 vd=normalize(vViewTS);float pf=1.0-smoothstep(7.0,13.0,length(vViewPosition));if(pf>0.0&&vd.z>0.02){vec2 duv=vd.xy/max(vd.z,0.3)*uPom*pf/'+steps+'.0;const float ls=1.0/'+steps+'.0;float cur=0.0;float dp=1.0-texture2DLodEXT(roughnessMap,pUv,0.0).r;for(int i=0;i<'+steps+';i++){if(cur>=dp)break;pUv-=duv;dp=1.0-texture2DLodEXT(roughnessMap,pUv,0.0).r;cur+=ls;}vec2 pv=pUv+duv;float af=dp-cur;float bf=(1.0-texture2DLodEXT(roughnessMap,pv,0.0).r)-cur+ls;pUv=mix(pUv,pv,clamp(af/(af-bf-0.0001),0.0,1.0));}}\n':'';
    sh.fragmentShader=('varying vec3 vViewTS;uniform float uWet;uniform vec2 uPom;\n'+sh.fragmentShader)
      .replace('#include <map_fragment>','vec2 pUv=vUv;\n'+pom+'float pudF=clamp(texture2D(roughnessMap,pUv).b*uWet,0.0,1.0);\n'+pu(C.map_fragment)+'\ndiffuseColor.rgb*=1.0-0.4*pudF;')
      .replace('#include <roughnessmap_fragment>',pu(C.roughnessmap_fragment)+'\nroughnessFactor=mix(roughnessFactor*(1.0-0.3*uWet),0.04,pudF);')
      .replace('#include <normal_fragment_maps>',pu(C.normal_fragment_maps).replace('mapN.xy *= normalScale;','mapN.xy *= normalScale*(1.0-pudF);'));};
  mat.needsUpdate=true;}
function hex(c){return '#'+c.toString(16).padStart(6,'0');}
/* ---- gfx v320 ---- */
(function(){const k='lights_pars_begin',a=THREE.ShaderChunk[k],b=a.replace(/float spotEffect\s*=\s*smoothstep\(\s*spotLight\.coneCos\s*,\s*spotLight\.penumbraCos\s*,\s*angleCos\s*\)\s*;/,'float spotEffect=smoothstep(spotLight.coneCos,spotLight.penumbraCos,angleCos);{float tQ=clamp((angleCos-spotLight.coneCos)/max(1.0-spotLight.coneCos,0.0001),0.0,1.0);spotEffect*=0.62+0.85*smoothstep(0.55,0.97,tQ)+0.14*smoothstep(0.06,0.16,tQ)*(1.0-smoothstep(0.16,0.3,tQ));}');if(a===b)console.warn('gfx: spot chunk not found');THREE.ShaderChunk[k]=b;})();
function envTex(){if(G.envT!==undefined)return G.envT;G.envT=null;try{const sc=new THREE.Scene(),bx=(w,h,d,x,y,z,r,g,b,back)=>{const m=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),new THREE.MeshBasicMaterial({side:back?THREE.BackSide:THREE.FrontSide}));m.material.color.setRGB(r,g,b);m.position.set(x,y,z);sc.add(m);};
  bx(14,5,14,0,0.4,0,0.011,0.012,0.014,true);bx(13.9,0.02,13.9,0,-2.05,0,0.02,0.017,0.014);/* a dark room, a slightly warmer floor */
  bx(2.6,0.04,0.34,-1.6,2.85,-2.2,1.5,1.36,1.15);bx(2.6,0.04,0.34,2.4,2.85,3.0,1.5,1.36,1.15);/* two ceiling strips */
  bx(0.04,2.2,1.2,-6.9,-0.9,1.5,0.1,0.14,0.2);/* a doorway with something paler beyond it */
  const pm=new THREE.PMREMGenerator(G.ren);G.envT=pm.fromScene(sc,0.035,0.1,40).texture;pm.dispose();}catch(e){console.warn('env',e);}return G.envT;}
function initRenderer(){const ren=new THREE.WebGLRenderer({canvas:$('gl'),antialias:S.set.gfx>=2,powerPreference:'high-performance'});ren.setPixelRatio(Math.min(devicePixelRatio,S.set.gfx>=3?2:S.set.gfx>=2?1.5:S.set.gfx>=1?1:0.75));ren.setSize(innerWidth,innerHeight);ren.shadowMap.enabled=S.set.gfx>=2;ren.debug.checkShaderErrors=/debug/.test(location.hash);ren.shadowMap.type=THREE.PCFSoftShadowMap;ren.outputEncoding=THREE.sRGBEncoding;ren.toneMapping=THREE.ACESFilmicToneMapping;ren.toneMappingExposure=1.0*S.set.bright;G.ren=ren;
  G.cam=new THREE.PerspectiveCamera(S.set.fov,innerWidth/innerHeight,0.05,120);addEventListener('resize',()=>{ren.setSize(innerWidth,innerHeight);G.cam.aspect=innerWidth/innerHeight;G.cam.updateProjectionMatrix();if(G.composer){attachComposer();}});}
const EDGE_SHADER={uniforms:{tDiffuse:{value:null},tDepth:{value:null},res:{value:new THREE.Vector2(1,1)},near:{value:0.05},far:{value:120},uAO:{value:1.0},uProj:{value:new THREE.Vector2(1,1)},time:{value:0},uRain:{value:0},uAberr:{value:0},uHurt:{value:0},uBlind:{value:0},uDanger:{value:0},uPulse:{value:0},uGrain:{value:0.028},uGrade:{value:0.45}},
 vertexShader:'varying vec2 vUv;void main(){vUv=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0);}',
 fragmentShader:'#include <packing>\nuniform sampler2D tDiffuse;uniform sampler2D tDepth;uniform vec2 res;uniform float near;uniform float far;uniform float uAO;uniform vec2 uProj;uniform float time;uniform float uRain;uniform float uAberr;uniform float uHurt;uniform float uBlind;uniform float uDanger;uniform float uPulse;uniform float uGrain;uniform float uGrade;varying vec2 vUv;float vz(vec2 uv){float d=texture2D(tDepth,uv).r;return -perspectiveDepthToViewZ(d,near,far);}vec3 vp(vec2 uv){float z=vz(uv);return vec3((uv*2.0-1.0)*uProj*z,-z);}void main(){vec4 col=texture2D(tDiffuse,vUv);if(uAberr>0.0001){vec2 dir=(vUv-0.5)*uAberr;col.r=texture2D(tDiffuse,vUv+dir).r;col.b=texture2D(tDiffuse,vUv-dir).b;}float zc=vz(vUv);if(uAO>0.0&&zc<far*0.9){vec2 px=1.0/res;vec3 p=vec3((vUv*2.0-1.0)*uProj*zc,-zc);vec3 pl=vp(vUv-vec2(px.x,0.)),pr=vp(vUv+vec2(px.x,0.)),pu=vp(vUv+vec2(0.,px.y)),pd=vp(vUv-vec2(0.,px.y));vec3 ddx=abs(pr.z-p.z)<abs(p.z-pl.z)?pr-p:p-pl;vec3 ddy=abs(pu.z-p.z)<abs(p.z-pd.z)?pu-p:p-pd;vec3 n=normalize(cross(ddx,ddy));float R=0.75;vec2 ruv=min(vec2(R)/(2.0*uProj*zc),vec2(0.1));float ign=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(0.06711056,0.00583715))));float occ=0.0;for(int i=0;i<16;i++){float fi=float(i);float a=fi*2.399963+ign*6.2832;vec3 v=vp(vUv+vec2(cos(a),sin(a))*sqrt((fi+0.5)/16.0)*ruv)-p;float vv=dot(v,v);occ+=max(1.0-vv/(R*R),0.0)*max(dot(v,n)-0.004*zc-0.008,0.0)*inversesqrt(vv+0.0004);}float ao=clamp(1.0-occ*uAO*0.3,0.0,1.0);ao=mix(ao,1.0,smoothstep(16.0,36.0,zc));float aL=dot(col.rgb,vec3(0.3,0.59,0.11));col.rgb*=mix(ao,1.0,smoothstep(0.5,0.95,aL));}float g=fract(sin(dot(vUv*res+time,vec2(12.9898,78.233)))*43758.5453);col.rgb+=(g-0.5)*uGrain;if(uRain>0.0){float cx=vUv.x*160.0;float sp=fract(sin(floor(cx)*91.7)*43758.5453);float y=fract(vUv.y*2.5+time*(2.0+sp*1.5)+sp*7.0);float w=1.0-smoothstep(0.0,0.22,abs(fract(cx)-0.5));float st=smoothstep(0.86,1.0,y)*w*step(0.72,sp);col.rgb+=st*uRain*0.22;}float vig=length(vUv-0.5);col.rgb*=1.0-0.2*smoothstep(0.36,0.8,vig);col.rgb*=1.0-uHurt*smoothstep(0.25,0.75,vig);col.rgb=mix(col.rgb,vec3(dot(col.rgb,vec3(0.3,0.59,0.11))),uHurt*0.55);col.rgb*=1.0-uBlind*smoothstep(0.1,0.6,vig);float dv=uDanger*(0.42+0.14*uPulse);col.rgb*=1.0-dv*smoothstep(0.26,0.85,vig);float lum=dot(col.rgb,vec3(0.3,0.59,0.11));col.rgb=mix(col.rgb,col.rgb*vec3(0.92,1.0,1.08),uGrade*(1.0-smoothstep(0.15,0.65,lum)));col.rgb=mix(col.rgb,col.rgb*vec3(1.06,1.0,0.94),uGrade*smoothstep(0.55,1.0,lum));gl_FragColor=col;}'};
function attachComposer(){if(!THREE.EffectComposer||!G.scene)return;try{const w=innerWidth,h=innerHeight;const pr=G.ren.getPixelRatio();const rt=new THREE.WebGLRenderTarget(w*pr,h*pr,{minFilter:THREE.LinearFilter,magFilter:THREE.LinearFilter,format:THREE.RGBAFormat});rt.depthTexture=new THREE.DepthTexture(w*pr,h*pr);rt.depthTexture.type=THREE.UnsignedIntType;
  const comp=new THREE.EffectComposer(G.ren,rt);comp.renderTarget1.depthTexture=new THREE.DepthTexture(w*pr,h*pr);comp.renderTarget1.depthTexture.type=THREE.UnsignedIntType;comp.addPass(new THREE.RenderPass(G.scene,G.cam));
  const edge=new THREE.ShaderPass(EDGE_SHADER);edge.uniforms.tDepth.value=rt.depthTexture;edge.uniforms.res.value.set(w*pr,h*pr);edge.uniforms.near.value=G.cam.near;edge.uniforms.far.value=G.cam.far;edge.material.depthWrite=false;edge.material.depthTest=false;comp.addPass(edge);G.edgePass=edge;
  const bloom=new THREE.UnrealBloomPass(new THREE.Vector2(w,h),0.5,0.4,0.86);comp.addPass(bloom);
  const gam=new THREE.ShaderPass(THREE.GammaCorrectionShader);gam.material.depthWrite=false;gam.material.depthTest=false;comp.addPass(gam);
  if(THREE.FXAAShader){const fx=new THREE.ShaderPass(THREE.FXAAShader);fx.uniforms.resolution.value.set(1/(w*pr),1/(h*pr));fx.material.depthWrite=false;fx.material.depthTest=false;comp.addPass(fx);G.fxaa=fx;}
  comp.setSize(w,h);G.composer=comp;G.bloom=bloom;}catch(e){console.warn('composer',e);G.composer=null;}}
let _glowTex=null;function glowTex(){if(_glowTex)return _glowTex;const c=document.createElement('canvas');c.width=c.height=128;const x=c.getContext('2d');const g=x.createRadialGradient(64,64,2,64,64,64);g.addColorStop(0,'rgba(255,255,255,1)');g.addColorStop(0.25,'rgba(255,255,255,0.45)');g.addColorStop(1,'rgba(255,255,255,0)');x.fillStyle=g;x.fillRect(0,0,128,128);_glowTex=new THREE.CanvasTexture(c);return _glowTex;}
function glowSprite(color,scale,opacity){const sp=new THREE.Sprite(new THREE.SpriteMaterial({map:glowTex(),color,transparent:true,blending:THREE.AdditiveBlending,depthWrite:false,opacity:opacity||0.4}));sp.scale.set(scale,scale*0.6,1);return sp;}
function surfaceAt(k,x,z){const c=cellAt(G.map,k,x,z);if(c===T_YARD)return 'gravel';if(c===T_STAIR)return 'metal';if(G.map.loc.wet)return 'wet';return 'concrete';}
const _decalTex={};const DECAL_PHRASES=["DON'T LOOK UP","IT HEARS YOU","THEY TAKE THE LOUD ONES","03:12","THE VAN LEFT WITHOUT US","WHISPER","NOT LOOT","GET OUT","IT ONLY MOVES WHEN YOU DON'T LOOK","WE ARE PART OF IT NOW","CLOSE THE DOORS BEHIND YOU","IT KNOWS YOUR VOICE","SHE WENT DOWN TO B3","TURN THE LIGHT OFF"];
function decalTex(kind,seed){const key=kind+':'+seed;if(_decalTex[key])return _decalTex[key];const r=mulberry(seed*131+7);const c=document.createElement('canvas');c.width=c.height=256;const x=c.getContext('2d');x.clearRect(0,0,256,256);
  const red=(a)=>'rgba('+(70+Math.floor(r()*40))+','+(6+Math.floor(r()*10))+','+(8+Math.floor(r()*8))+','+a+')';
  if(kind==='blood'){for(let i=0;i<14;i++){x.fillStyle=red(0.55+r()*0.4);x.beginPath();x.ellipse(128+(r()-0.5)*120,128+(r()-0.5)*120,20+r()*55,14+r()*40,r()*6.28,0,6.28);x.fill();}for(let i=0;i<40;i++){x.fillStyle=red(0.6+r()*0.4);x.beginPath();x.arc(r()*256,r()*256,1+r()*4,0,6.28);x.fill();}}
  else if(kind==='claw'){x.lineCap='round';for(let s=0;s<4;s++){const w=5+r()*5;x.lineWidth=w;x.strokeStyle='rgba('+(20+Math.floor(r()*30))+',12,10,'+(0.75+r()*0.25)+')';x.beginPath();const ox=40+s*48+(r()-0.5)*18;x.moveTo(ox+30,20+r()*30);x.quadraticCurveTo(ox+(r()-0.5)*30,128,ox-30,230-r()*30);x.stroke();x.lineWidth=w*0.4;x.strokeStyle=red(0.6);x.beginPath();x.moveTo(ox+28,40);x.quadraticCurveTo(ox+(r()-0.5)*20,128,ox-26,210);x.stroke();}}
  else if(kind==='hand'){x.fillStyle=red(0.8);x.beginPath();x.ellipse(128,150,46,58,0,0,6.28);x.fill();for(let f=0;f<5;f++){const a=-1.25+f*0.62;const L=f===0?55:(f===2?95:85);x.beginPath();x.ellipse(128+Math.sin(a)*(60+L*0.5),150-Math.cos(a)*(60+L*0.5)+(f===0?20:0),13,L*0.5,a,0,6.28);x.fill();}x.globalAlpha=0.45;for(let i=0;i<5;i++){x.fillRect(100+r()*60,190+i*12,8+r()*40,3);}x.globalAlpha=1;}
  else if(kind==='crack'){x.lineCap='round';x.strokeStyle='rgba(12,12,14,0.85)';for(let s=0;s<5;s++){x.lineWidth=2+r()*3;x.beginPath();let px=128+(r()-0.5)*40,py=128+(r()-0.5)*40;x.moveTo(px,py);for(let i=0;i<6;i++){px+=(r()-0.5)*70;py+=(r()-0.5)*70;x.lineTo(px,py);}x.stroke();}x.fillStyle='rgba(40,38,34,0.35)';for(let i=0;i<30;i++){x.beginPath();x.arc(128+(r()-0.5)*160,128+(r()-0.5)*160,1+r()*5,0,6.28);x.fill();}}
  else if(kind==='text'){const ph=DECAL_PHRASES[Math.floor(r()*DECAL_PHRASES.length)];x.save();x.translate(128,128);x.rotate((r()-0.5)*0.22);x.fillStyle=r()<0.5?red(0.9):'rgba(25,22,20,0.9)';x.font='bold '+(ph.length>14?30:40)+'px "Segoe Print","Comic Sans MS",cursive';x.textAlign='center';x.textBaseline='middle';const words=ph.split(' ');const lines=[];let cur='';for(const w of words){if((cur+' '+w).trim().length>13){lines.push(cur.trim());cur=w;}else cur+=' '+w;}lines.push(cur.trim());lines.forEach((l,i)=>x.fillText(l,0,(i-(lines.length-1)/2)*44));x.restore();}
  const t=new THREE.CanvasTexture(c);t.anisotropy=4;_decalTex[key]=t;return t;}
/* ---- decals v200 ---- */
function bloodTex(kind,v){const key='b:'+kind+':'+v;if(_decalTex[key])return _decalTex[key];const N=(kind==='foot'||kind==='hand'||kind==='drops')?256:512,S=N/512,r=mulberry(v*977+kind.length*131+5),F=new Float32Array(N*N),H=N/2;
  /* thickness field: every stamp adds a soft blob, overlapping blobs merge like liquid */
  const st=(cx,cy,rad,amp)=>{if(rad<0.6)rad=0.6;const x0=Math.max(0,Math.floor(cx-rad)),x1=Math.min(N-1,Math.ceil(cx+rad)),y0=Math.max(0,Math.floor(cy-rad)),y1=Math.min(N-1,Math.ceil(cy+rad)),ir=1/(rad*rad);for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++){const d=((x-cx)*(x-cx)+(y-cy)*(y-cy))*ir;if(d<1){const q=1-d;F[y*N+x]+=amp*q*q;}}};
  if(kind==='pool'){let px=H,py=H;for(let i=0;i<34;i++){st(px,py,(28+r()*52)*S,0.55+r()*0.4);const a=r()*TAU;px=clamp(px+Math.cos(a)*42*S,N*0.3,N*0.7);py=clamp(py+Math.sin(a)*42*S,N*0.3,N*0.7);}
    for(let i=0;i<26;i++){const a=r()*TAU,d=(120+r()*110)*S;st(H+Math.cos(a)*d,H+Math.sin(a)*d,(3+r()*r()*14)*S,0.6+r()*0.5);}}
  else if(kind==='splat'){for(let i=0;i<8;i++)st(H+(r()-0.5)*50*S,H+(r()-0.5)*50*S,(20+r()*34)*S,0.6+r()*0.4);
    const nr=14+Math.floor(r()*10);for(let j=0;j<nr;j++){const a=r()*TAU,len=(70+r()*150)*S,base=(2.5+r()*4)*S;for(let d=34*S;d<len;){const rad=base*(0.6+1.6*d/len);st(H+Math.cos(a)*d,H+Math.sin(a)*d,rad,0.5);d+=rad*0.8;}}   /* cast-off: thin tails, heavy heads */
    for(let i=0;i<170;i++){const a=r()*TAU,d=(40+r()*200)*S;st(H+Math.cos(a)*d,H+Math.sin(a)*d,(0.8+r()*2.6)*S,0.7);}}
  else if(kind==='drag'){for(let i=0;i<10;i++)st(H+(r()-0.5)*90*S,(50+r()*50)*S,(26+r()*36)*S,0.6+r()*0.3);   /* a pool at the top of the texture, then dry-brushed streaks down it */
    const ns=7+Math.floor(r()*5);for(let j=0;j<ns;j++){const x=H+(j-(ns-1)/2)*(18+r()*8)*S+(r()-0.5)*10*S,w=(4+r()*9)*S,wob=r()*6;let amp=0.5+r()*0.4;for(let y=70*S;y<N-12*S;y+=w*0.8){amp*=0.992;if(r()<0.04)amp*=0.6;if(amp<0.12&&r()<0.3)break;st(x+Math.sin(y/(60*S)+wob)*10*S,y,w*(0.7+r()*0.5),amp*(0.5+r()*0.5));}}}
  else if(kind==='drips'){for(let i=0;i<9;i++)st(H+(r()-0.5)*150*S,(110+(r()-0.5)*90)*S,(18+r()*34)*S,0.55+r()*0.4);   /* a hit high on the wall that has run */
    for(let i=0;i<90;i++){const a=r()*TAU,d=(30+r()*150)*S;st(H+Math.cos(a)*d*1.2,120*S+Math.sin(a)*d*0.7,(1+r()*4)*S,0.7);}
    const nd=6+Math.floor(r()*6);for(let j=0;j<nd;j++){const x=H+(r()-0.5)*190*S,end=Math.min(N-14*S,(220+r()*250)*S);let w=(3+r()*5)*S,y=(110+r()*40)*S;for(;y<end;y+=w*0.7){st(x+Math.sin(y/(40*S))*1.5*S,y,w,0.5);w*=0.997;}st(x,y,w*1.7,0.8);}}
  else if(kind==='hand'){st(128,152,40,0.9);st(118,172,30,0.7);st(138,170,28,0.6);   /* a palm pressed and dragged down */
    for(let f=0;f<5;f++){const a=f===0?-1.15:-0.5+(f-1)*0.33,L=f===0?3:4,o=f===0?36:46;for(let g=0;g<L;g++)st(128+Math.sin(a)*(o+g*17),152-Math.cos(a)*(o+g*17)+(f===0?14:0),10-g*0.7,g===L-1?0.9:0.62);}
    for(let j=0;j<6;j++){const x=96+j*13+(r()-0.5)*6;let amp=0.5+r()*0.3;for(let y=186;y<250;y+=5){amp*=0.9;st(x,y,5+r()*2,amp);}}}
  else if(kind==='foot'){const mir=v%2?-1:1;for(let y=22;y<236;y++)for(let x=60;x<196;x++){const u=(x-128)*mir,tread=((y+((u+60)>>4)*5)%15)<10?1:0;let f=0;   /* a boot sole with its tread, toe up */
      if(y<150){const ny=(y-88)/66,nx=(u-4)/(44-6*Math.max(0,-ny));if(nx*nx+ny*ny<1)f=tread;}else if(y>168){const ny=(y-200)/34,nx=(u+2)/34;if(nx*nx*nx*nx+ny*ny*ny*ny<1)f=tread;}
      if(f)F[y*N+x]=0.5+0.4*r();}}
  else{for(let i=0;i<22;i++){const a=r()*TAU,d=r()*r()*100;st(H+Math.cos(a)*d,H+Math.sin(a)*d,1.5+r()*r()*10,0.7+r()*0.4);}}
  const G0=25,L=new Float32Array(G0*G0);for(let i=0;i<L.length;i++)L[i]=r();const nz=(u,w)=>{u*=G0-1;w*=G0-1;const x0=Math.min(G0-2,Math.floor(u)),y0=Math.min(G0-2,Math.floor(w)),fx=u-x0,fy=w-y0;return (L[y0*G0+x0]*(1-fx)+L[y0*G0+x0+1]*fx)*(1-fy)+(L[(y0+1)*G0+x0]*(1-fx)+L[(y0+1)*G0+x0+1]*fx)*fy;};
  const mk=()=>{const c=document.createElement('canvas');c.width=c.height=N;return c;},c=mk(),x=c.getContext('2d'),id=x.createImageData(N,N),d=id.data,pc=mk(),px2=pc.getContext('2d'),pid=px2.createImageData(N,N),pd=pid.data;
  const age=(kind==='foot'||kind==='drag')?0.45+r()*0.4:r()*0.85,sm=t=>{t=t<0?0:t>1?1:t;return t*t*(3-2*t);},dry=kind==='foot'?0.55:1;
  for(let j=0,i=0;j<N;j++)for(let k=0;k<N;k++,i++){const n=nz(k/N,j/N),f=F[i]>0.02?F[i]+(n-0.5)*0.12:0,a=sm((f-0.16)/0.14)*(kind==='foot'?sm((n-0.25)*3):1),o=i*4;pd[o+3]=255;
    if(a<=0){pd[o+1]=255;continue;}const t=Math.pow(sm((f-0.2)/0.9),0.6),ring=a*(1-sm((f-0.3)/0.22)),q=(0.88+0.24*n)*(1-0.32*ring);   /* thin film is brighter and browner; the edge dries dark */
    d[o]=((104-56*age)*(1-t)+(68-42*age)*t)*q;d[o+1]=((9+6*age)*(1-t)+(3+3*age)*t)*q;d[o+2]=(9*(1-t)+(6-age)*t)*q;d[o+3]=255*a*(0.78+0.22*t)*dry;
    pd[o]=255*a*(0.35+0.65*t);pd[o+1]=255*Math.min(1,Math.max(0.08,0.7-0.6*t+age*0.35));}
  x.putImageData(id,0,0);px2.putImageData(pid,0,0);const T=cv=>{const t=new THREE.CanvasTexture(cv);t.anisotropy=4;return t;};return _decalTex[key]={map:T(c),pack:T(pc)};}
function bloodMat(kind,v,op){const key='bm:'+kind+':'+v;let m=_decalTex[key];if(!m){const t=bloodTex(kind,v);m=_decalTex[key]=new THREE.MeshStandardMaterial({map:t.map,bumpMap:t.pack,bumpScale:0.02,roughnessMap:t.pack,roughness:1,metalness:0,transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-2});}
  if(op!==undefined&&op<0.99){m=m.clone();m.opacity=op;}return m;}
let _bloodGeo=null;
/* fresh blood under whoever was just hurt (local, cosmetic) */
function spawnBlood(x,z,k,kind,size){const lay=G.map&&G.map.layers[k];if(!lay||!lay.grp)return;G.bloodFx=G.bloodFx||[];const p=new THREE.Mesh(_bloodGeo||(_bloodGeo=new THREE.PlaneGeometry(1,1)),bloodMat(kind,Math.floor(Math.random()*3)));
  p.scale.set(size,size,1);p.position.set(x,layerY(k)+0.013+(G.bloodFx.length%7)*0.0005,z);p.rotation.x=-Math.PI/2;p.rotation.z=Math.random()*TAU;p.renderOrder=3;lay.grp.add(p);G.bloodFx.push(p);if(G.bloodFx.length>28){const o=G.bloodFx.shift();if(o.parent)o.parent.remove(o);}}
const DECO_RULES=["THE LOOT IS NOT WORTH IT","QUIET SAVES LIVES","NEVER SPLIT UP BELOW B2","IF IT WAVES DO NOT WAVE BACK","LIGHTS OFF. EYES DOWN.","COUNT YOUR CREW. COUNT AGAIN."];
function decoTex(kind,v){const key='d:'+kind+':'+v;if(_decalTex[key])return _decalTex[key];const r=mulberry(v*613+kind.length*71+3),W=256,H=kind==='poster'?362:256,c=document.createElement('canvas');c.width=W;c.height=H;const x=c.getContext('2d');
  const F=(px,wt)=>(wt||700)+' '+px+'px "Barlow Condensed",Bahnschrift,"Arial Narrow",sans-serif',tx=(s,px0,py0,px,col,wt,al)=>{x.font=F(px,wt);x.fillStyle=col;x.textAlign=al||'center';x.textBaseline='middle';x.fillText(s,px0,py0);};
  const wrap=(s,n)=>{const out=[];let cur='';for(const w of s.split(' ')){if((cur+' '+w).trim().length>n){out.push(cur.trim());cur=w;}else cur+=' '+w;}out.push(cur.trim());return out;};
  const cut=pts=>{x.globalCompositeOperation='destination-out';x.beginPath();pts.forEach((p,i)=>i?x.lineTo(p[0],p[1]):x.moveTo(p[0],p[1]));x.fill();x.globalCompositeOperation='source-over';};
  const grime=(n,a)=>{for(let i=0;i<n;i++){const gx=r()*W,gy=r()*H,gr=10+r()*60,g=x.createRadialGradient(gx,gy,0,gx,gy,gr);g.addColorStop(0,'rgba(50,34,14,'+(a*r()).toFixed(2)+')');g.addColorStop(1,'rgba(50,34,14,0)');x.fillStyle=g;x.fillRect(gx-gr,gy-gr,gr*2,gr*2);}};
  if(kind==='poster'){const pal=[['#c9c1a6','#1c1a17','#8a1a12'],['#b9bfb0','#15191a','#c7861c'],['#d3cbb8','#201a14','#22505a']][v%3],d=v%5;x.fillStyle=pal[0];x.fillRect(8,8,W-16,H-16);
    if(d===0){x.fillStyle=pal[2];x.fillRect(8,8,W-16,70);tx('MISSING',128,44,62,pal[0]);x.fillStyle='#2a2723';x.fillRect(64,92,128,140);x.fillStyle='#6f695c';x.beginPath();x.arc(128,150,30,0,TAU);x.fill();x.beginPath();x.ellipse(128,232,52,40,0,Math.PI,0);x.fill();
      x.strokeStyle='#14110e';x.lineWidth=4;for(const ex of [116,140]){x.beginPath();x.moveTo(ex-8,142);x.lineTo(ex+8,152);x.moveTo(ex+8,142);x.lineTo(ex-8,152);x.stroke();}
      tx('RECRUIT-'+(10+Math.floor(r()*89)),128,256,30,pal[1]);tx('LAST SEEN ON B'+(1+Math.floor(r()*4)),128,284,19,pal[1],500);tx('DO NOT GO LOOKING',128,306,19,pal[2]);
      x.strokeStyle=pal[1];x.lineWidth=1;for(let i=1;i<8;i++){x.beginPath();x.moveTo(8+i*30,322);x.lineTo(8+i*30,H-8);x.stroke();}for(let i=0;i<8;i++)if(r()<0.4)cut([[8+i*30,322],[38+i*30,322],[38+i*30,H],[8+i*30,H]]);}
    else if(d===1){tx('DEAD AIR RECOVERY SERVICES',128,30,15,pal[1],600);x.fillStyle=pal[1];x.fillRect(24,44,W-48,3);const n=1+Math.floor(r()*9);tx('RULE '+n,128,96,74,pal[2]);wrap(DECO_RULES[(v+n)%DECO_RULES.length],13).forEach((l,i)=>tx(l,128,170+i*42,38,pal[1]));x.fillStyle=pal[1];x.fillRect(8,H-52,W-16,44);tx('HEAD OFFICE CANNOT HEAR YOU',128,H-30,16,pal[0],600);}
    else if(d===2){x.fillStyle='#c79a18';x.fillRect(8,8,W-16,H-16);x.strokeStyle='#14130f';x.lineWidth=8;x.strokeRect(20,20,W-40,H-40);x.fillStyle='#14130f';x.beginPath();x.moveTo(128,60);x.lineTo(206,196);x.lineTo(50,196);x.closePath();x.fill();x.fillStyle='#c79a18';x.beginPath();x.moveTo(128,88);x.lineTo(182,182);x.lineTo(74,182);x.closePath();x.fill();tx('!',128,146,84,'#14130f');
      ['AUTHORISED','RECOVERY CREWS','ONLY'].forEach((l,i)=>tx(l,128,236+i*34,32,'#14130f'));}
    else if(d===3){tx('EVACUATION PLAN',128,34,30,pal[1]);tx('LEVEL B'+(1+Math.floor(r()*4)),128,60,17,pal[1],500);x.strokeStyle='#4a4a44';x.lineWidth=2;for(let i=0;i<7;i++)x.strokeRect(30+Math.floor(r()*4)*48,84+Math.floor(r()*4)*50,48,50);x.strokeRect(30,84,196,204);
      x.strokeStyle='#2c7a3a';x.lineWidth=5;x.beginPath();x.moveTo(60,260);x.lineTo(60,180);x.lineTo(150,180);x.lineTo(150,110);x.lineTo(214,110);x.stroke();x.fillStyle='#2c7a3a';x.beginPath();x.moveTo(226,110);x.lineTo(208,100);x.lineTo(208,120);x.fill();x.fillStyle='#b3201a';x.beginPath();x.arc(60,260,8,0,TAU);x.fill();tx('YOU ARE HERE',128,312,16,pal[1],600);
      x.save();x.translate(128,196);x.rotate(-0.2);x.font='bold 50px "Segoe Print","Comic Sans MS",cursive';x.fillStyle='rgba(120,14,10,0.9)';x.textAlign='center';x.fillText('NO EXIT',0,0);x.restore();}
    else{tx('DAYS WITHOUT',128,40,32,pal[1]);tx('AN INCIDENT',128,74,32,pal[1]);x.fillStyle='#1b1a17';x.fillRect(58,104,140,150);tx('0',128,184,130,'#d8d2bd');tx(String(3+Math.floor(r()*40)),200,120,30,pal[2]);x.strokeStyle=pal[2];x.lineWidth=4;x.beginPath();x.moveTo(176,128);x.lineTo(226,110);x.stroke();tx('REPORT EVERYTHING',128,286,20,pal[1],600);tx('TO NO ONE',128,312,20,pal[2]);}
    grime(9,0.3);x.strokeStyle='rgba(0,0,0,0.12)';x.lineWidth=1;x.beginPath();x.moveTo(8,H/2);x.lineTo(W-8,H/2+2);x.moveTo(W/2,8);x.lineTo(W/2+1,H-8);x.stroke();
    const cr=r()<0.5;cut(cr?[[0,H],[60+r()*40,H],[0,H-50-r()*40]]:[[W,0],[W-50-r()*40,0],[W,60+r()*40]]);
    x.fillStyle='rgba(196,186,140,0.75)';for(const [tx0,ty0,ta] of [[26,12,-0.5],[W-26,12,0.5]]){x.save();x.translate(tx0,ty0);x.rotate(ta);x.fillRect(-20,-7,40,14);x.restore();}}
  else if(kind==='sign'){const d=v%4,bg=['#1f6b3a','#b8891a','#b8891a','#7a1512'][d],fg=d===0||d===3?'#e4dfcf':'#15140f';x.fillStyle=bg;x.fillRect(14,44,W-28,H-88);x.strokeStyle=fg;x.lineWidth=5;x.strokeRect(24,54,W-48,H-108);
    if(d===0){tx('EXIT',104,128,76,fg);x.fillStyle=fg;x.beginPath();x.moveTo(228,128);x.lineTo(196,102);x.lineTo(196,154);x.fill();}
    else if(d===1){tx('KEEP DOORS',128,104,42,fg);tx('SHUT',128,152,54,fg);}
    else if(d===2){x.fillStyle=fg;for(let i=0;i<3;i++){const a=-Math.PI/2+i*TAU/3;x.beginPath();x.moveTo(80,112);x.arc(80,112,44,a-0.5,a+0.5);x.fill();}x.fillStyle=bg;x.beginPath();x.arc(80,112,13,0,TAU);x.fill();x.fillStyle=fg;x.beginPath();x.arc(80,112,8,0,TAU);x.fill();tx('CAUTION',180,100,30,fg);tx('SEALED AREA',180,134,19,fg,600);tx('DO NOT OPEN',128,182,24,fg);}
    else{tx('NO LIGHT',128,100,50,fg);tx('BEYOND THIS POINT',128,150,26,fg);}
    for(const [bx,by] of [[30,60],[W-30,60],[30,H-60],[W-30,H-60]]){x.fillStyle='#2a2a2a';x.beginPath();x.arc(bx,by,5,0,TAU);x.fill();const g=x.createLinearGradient(0,by,0,by+60);g.addColorStop(0,'rgba(90,44,14,0.55)');g.addColorStop(1,'rgba(90,44,14,0)');x.fillStyle=g;x.fillRect(bx-4,by,8,60);}
    for(let i=0;i<60;i++){x.fillStyle='rgba(84,40,14,'+(r()*0.5).toFixed(2)+')';const s=2+r()*9;x.fillRect(14+r()*(W-28-s),44+r()*(H-88-s),s,s*(0.5+r()));}}
  else if(kind==='tally'){x.lineCap='round';const ng=5+Math.floor(r()*5);for(let g=0;g<ng;g++){const gx=28+(g%3)*78+(r()-0.5)*10,gy=44+Math.floor(g/3)*74+(r()-0.5)*8,m=g===ng-1?1+Math.floor(r()*4):5;
      for(let pass=0;pass<2;pass++){x.strokeStyle=pass?'rgba(206,200,182,0.8)':'rgba(10,9,8,0.6)';x.lineWidth=pass?2.5:4;for(let i=0;i<Math.min(4,m);i++){x.beginPath();x.moveTo(gx+i*13+(pass?0:1.5),gy+(pass?0:1.5));x.lineTo(gx+i*13+(r()-0.5)*5+(pass?0:1.5),gy+48+(pass?0:1.5));x.stroke();}if(m===5){x.beginPath();x.moveTo(gx-8,gy+38);x.lineTo(gx+48,gy+10);x.stroke();}}}
    x.font='bold 30px "Segoe Print","Comic Sans MS",cursive';x.fillStyle='rgba(206,200,182,0.7)';x.textAlign='center';x.fillText(['STILL HERE','SO QUIET','IT COUNTS TOO'][v%3],128,232);}
  else if(kind==='web'){x.lineCap='round';const rad=[];for(let a=0;a<=Math.PI/2+0.01;a+=Math.PI/2/(7+v%3))rad.push(a+(r()-0.5)*0.05);   /* a quarter web hung from the top-left corner */
    x.strokeStyle='rgba(214,218,220,0.7)';x.lineWidth=1.8;for(const a of rad){x.beginPath();x.moveTo(0,0);x.lineTo(Math.cos(a)*250,Math.sin(a)*250);x.stroke();}
    for(let d=26;d<240;d+=16+r()*14){x.strokeStyle='rgba(214,218,220,'+(0.68-d/520).toFixed(2)+')';x.lineWidth=1.4;for(let i=0;i<rad.length-1;i++){if(r()<0.1)continue;const a0=rad[i],a1=rad[i+1],am=(a0+a1)/2,dd=d*(1+(r()-0.5)*0.06);x.beginPath();x.moveTo(Math.cos(a0)*dd,Math.sin(a0)*dd);x.quadraticCurveTo(Math.cos(am)*dd*0.86,Math.sin(am)*dd*0.86,Math.cos(a1)*dd,Math.sin(a1)*dd);x.stroke();}}
    const g=x.createRadialGradient(0,0,0,0,0,110);g.addColorStop(0,'rgba(200,204,206,0.5)');g.addColorStop(1,'rgba(200,204,206,0)');x.fillStyle=g;x.fillRect(0,0,120,120);for(let i=0;i<14;i++){x.fillStyle='rgba(190,190,186,0.5)';x.beginPath();x.arc(r()*r()*220,r()*r()*220,1+r()*2.5,0,TAU);x.fill();}}
  else if(kind==='mould'){for(let i=0;i<1100;i++){const u=r(),w=r()*r(),gx=128+(u-0.5)*220*(0.5+w),gy=H-6-w*230,s=0.8+r()*r()*4.5;x.fillStyle='rgba('+(8+r()*12|0)+','+(13+r()*15|0)+','+(7+r()*8|0)+','+(0.25+r()*0.45).toFixed(2)+')';x.beginPath();x.arc(gx,gy,s,0,TAU);x.fill();}   /* creeping up from the floor */
    const g=x.createLinearGradient(0,H-90,0,H);g.addColorStop(0,'rgba(10,16,8,0)');g.addColorStop(1,'rgba(10,16,8,0.55)');x.fillStyle=g;x.fillRect(20,H-90,W-40,90);}
  else{const g=x.createRadialGradient(128,H+20,10,128,H-40,210);g.addColorStop(0,'rgba(4,4,4,0.92)');g.addColorStop(0.5,'rgba(8,7,6,0.55)');g.addColorStop(1,'rgba(8,7,6,0)');x.fillStyle=g;x.fillRect(0,0,W,H);   /* soot fanning up a wall */
    x.globalCompositeOperation='destination-out';for(let i=0;i<70;i++){x.fillStyle='rgba(0,0,0,'+(r()*0.35).toFixed(2)+')';x.fillRect(r()*W,r()*H*0.8,2+r()*10,30+r()*120);}x.globalCompositeOperation='source-over';}
  const t=new THREE.CanvasTexture(c);t.anisotropy=4;return _decalTex[key]=t;}
function decoMat(kind,v){const key='dm:'+kind+':'+v;return _decalTex[key]||(_decalTex[key]=new THREE.MeshStandardMaterial({map:decoTex(kind,v),transparent:true,depthWrite:false,roughness:kind==='sign'?0.55:0.92,metalness:kind==='sign'?0.4:0,side:kind==='web'?THREE.DoubleSide:THREE.FrontSide,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-2}));}
function buildDecals(map,k,lay,grp,y){try{const seed=(map.seed!==undefined?map.seed:(G.mission&&G.mission.seed!==undefined?G.mission.seed:1));const rng=mulberry(seed*7+k*7919+13),ri2=n=>Math.floor(rng()*n);if(k===0){G.bloodFx=[];for(let v=0;v<3;v++){bloodMat('drops',v);bloodMat('splat',v);}}
  const mat=(kind,s)=>new THREE.MeshStandardMaterial({map:decalTex(kind,s),transparent:true,depthWrite:false,roughness:0.45,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-2});
  let lift=0;const addPlane=(w,h,m,x,yy,z,ry,flat)=>{const p=new THREE.Mesh(new THREE.PlaneGeometry(w,h),m);p.position.set(x,yy+(flat?(lift=(lift+1)%9)*0.0006:0),z);if(flat){p.rotation.x=-Math.PI/2;p.rotation.z=ry;}else p.rotation.y=ry;p.renderOrder=3;p.userData.own=true;grp.add(p);return p;};
  const rooms=lay.rooms.filter(r=>r.type!=='hall');if(!rooms.length)return;const inRoom=r=>[(r.x+0.6+rng()*(r.w-1.2))*CELL,(r.z+0.6+rng()*(r.h-1.2))*CELL],open=(x,z)=>walkable(map,k,Math.floor(x/CELL),Math.floor(z/CELL));
  /* floor: pools and impact splatters, more as you go down */const nb=2+k+ri2(2);for(let i=0;i<nb;i++){const [x,z]=inRoom(rooms[ri2(rooms.length)]);const sp=rng()<0.4,sz=sp?1.3+rng()*0.9:0.8+rng()*1.3;addPlane(sz,sz,bloodMat(sp?'splat':'pool',ri2(sp?3:4)),x,y+0.012,z,rng()*TAU,true);}
  /* something was dragged: a pool, then a long smear */const nd=(k>=1?1:0)+(rng()<0.6?1:0);for(let i=0;i<nd;i++){const [ax,az]=inRoom(rooms[ri2(rooms.length)]);const th=rng()*TAU,len=2.2+rng()*2.2,dx=Math.sin(th),dz=Math.cos(th);if(!open(ax+dx*len*0.8,az+dz*len*0.8))continue;addPlane(1.0,len,bloodMat('drag',ri2(2)),ax+dx*len*0.3,y+0.012,az+dz*len*0.3,th,true);}
  /* someone walked out of it */const nf=(k>=1||rng()<0.5)?1:0;for(let i=0;i<nf;i++){const [ax,az]=inRoom(rooms[ri2(rooms.length)]);let th=rng()*TAU,px=ax,pz=az;addPlane(0.9,0.9,bloodMat('pool',ri2(4)),ax,y+0.012,az,rng()*TAU,true);const n=7+ri2(5);
    for(let s=1;s<=n;s++){th+=(rng()-0.5)*0.35;px+=Math.sin(th)*0.4;pz+=Math.cos(th)*0.4;if(!open(px,pz))break;const side=s%2?1:-1;addPlane(0.34,0.34,bloodMat('foot',s%2,Math.max(0.12,1-s/(n+1))),px+Math.cos(th)*0.11*side,y+0.012,pz-Math.sin(th)*0.11*side,th+Math.PI,true);}}
  /* walls */const walls=lay.walls.filter(w=>!w.win&&w.len>=1);if(!walls.length)return;
  const onWall=(fn)=>{const w=walls[ri2(walls.length)];const nxs=w.rot===1?[[1,0],[-1,0]]:[[0,1],[0,-1]];const ok=nxs.filter(n=>open(w.x+n[0]*0.8,w.z+n[1]*0.8));if(!ok.length)return;const n=ok[ri2(ok.length)],ry=Math.atan2(n[0],n[1]),off=0.14,sl=(rng()-0.5)*Math.max(0,w.len-1.2);fn(w.x+n[0]*off+(w.rot===1?0:sl),w.z+n[1]*off+(w.rot===1?sl:0),ry);};
  const nw=3+k+ri2(2);for(let i=0;i<nw;i++)onWall((sx,sz,ry)=>{const q=rng();if(q<0.3)addPlane(0.8,0.9,mat('claw',ri2(4)+1),sx,y+1.35+(rng()-0.5)*0.4,sz,ry,false);else if(q<0.62)addPlane(0.5,0.5,bloodMat('hand',ri2(3)),sx,y+1.1+(rng()-0.5)*0.4,sz,ry,false);else addPlane(1.5,1.5,bloodMat('drips',ri2(3)),sx,y+1.25+(rng()-0.5)*0.3,sz,ry,false);});
  if(k>=1||rng()<0.4)onWall((sx,sz,ry)=>addPlane(1.5,1.5,mat('text',ri2(1e6)),sx,y+1.55,sz,ry,false));
  /* decorations: what the people who worked here put up, and what has grown since */
  const np=3+ri2(3);for(let i=0;i<np;i++)onWall((sx,sz,ry)=>{if(rng()<0.6)addPlane(0.46,0.65,decoMat('poster',ri2(15)),sx,y+1.5+(rng()-0.5)*0.15,sz,ry,false).rotation.z=(rng()-0.5)*0.08;else addPlane(0.5,0.5,decoMat('sign',ri2(4)),sx,y+1.75,sz,ry,false);});
  if(k>=1&&rng()<0.7)onWall((sx,sz,ry)=>addPlane(0.7,0.7,decoMat('tally',ri2(3)),sx,y+1.15,sz,ry,false));
  const nm=1+ri2(2)+(map.loc.wet?2:0);for(let i=0;i<nm;i++)onWall((sx,sz,ry)=>addPlane(1.3,1.3,decoMat('mould',ri2(3)),sx,y+0.66,sz,ry,false));
  if(rng()<0.5)onWall((sx,sz,ry)=>addPlane(1.6,1.6,decoMat('scorch',ri2(2)),sx,y+0.81,sz,ry,false));
  /* cobwebs where two walls meet the ceiling */const top=y+WALL_H-(Assets.g.kit?(ARCH_DROP[archStyle(map)[4]]||0):0)-0.02,nc=3+ri2(3);
  for(let i=0;i<nc;i++){const r=rooms[ri2(rooms.length)],cx=ri2(2),cz=ri2(2),wx=(r.x+cx*r.w)*CELL,wz=(r.z+cz*r.h)*CELL,ix=cx?-1:1,iz=cz?-1:1,s=0.9+rng()*0.5,m=decoMat('web',ri2(3));
    /* one sheet flat on each wall, both hung from the corner */const a=addPlane(s,s,m,wx+ix*0.135,top-s/2,wz+iz*s/2,ix>0?Math.PI/2:-Math.PI/2,false),b=addPlane(s,s,m,wx+ix*s/2,top-s/2,wz+iz*0.135,iz>0?0:Math.PI,false);
    if(ix*iz>0)a.scale.x=-1;else b.scale.x=-1;}
  }catch(e){console.warn('decals',e);}}
function buildHazards(map,k,lay,grp,y){try{G.wires=G.wires||[];G.gasRooms=G.gasRooms||[];
  for(const w of lay.weak||[]){const m=new THREE.MeshStandardMaterial({map:decalTex('crack',w[0]*131+w[1]*7+k),transparent:true,depthWrite:false,roughness:0.9,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-2});const p=new THREE.Mesh(new THREE.PlaneGeometry(CELL*0.95,CELL*0.95),m);p.position.set((w[0]+0.5)*CELL,y+0.014,(w[1]+0.5)*CELL);p.rotation.x=-Math.PI/2;p.renderOrder=3;p.userData.own=true;grp.add(p);lay.crack=lay.crack||{};lay.crack[w[0]+','+w[1]]=p;}
  for(const r of lay.rooms){if(!r.gas)continue;const w=r.w*CELL-0.3,d=r.h*CELL-0.3;const vol=new THREE.Mesh(new THREE.BoxGeometry(w,1.9,d),new THREE.MeshBasicMaterial({color:0x7fa83a,transparent:true,opacity:0.11,depthWrite:false,fog:false}));vol.position.set(r.cx,y+0.95,r.cz);vol.renderOrder=4;vol.userData.own=true;grp.add(vol);const gl=xLight(0x8fc04a,0.45,Math.max(w,d),2,k);gl.position.set(r.cx,y+1.2,r.cz);G.gasRooms.push({k,id:r.id,vol});}
  for(const wr of lay.wires||[]){const g=new THREE.Group();g.position.set(wr.x,y,wr.z);const cab=new THREE.Mesh(new THREE.BoxGeometry(0.05,1.7,0.05),new THREE.MeshStandardMaterial({color:0x111111,roughness:0.6}));cab.position.y=WALL_H-0.85;cab.rotation.z=0.18;g.add(cab);const tip=new THREE.Mesh(new THREE.SphereGeometry(0.05,6,6),new THREE.MeshBasicMaterial({color:0xcfe8ff}));tip.position.set(0.15,WALL_H-1.72,0);g.add(tip);const li=xLight(0x9fd0ff,0,4,2,k);li.position.set(wr.x+0.15,y+WALL_H-1.6,wr.z);const sp=glowSprite(0xbfe4ff,0.9,0.9);sp.position.set(0.15,WALL_H-1.6,0);sp.visible=false;g.add(sp);grp.add(g);G.wires.push({x:wr.x,z:wr.z,k,li,sp,t:Math.random()*3,cool:0});}
  }catch(e){console.warn('hazards',e);}}
function breakFloor(k,cx,cz,silent){const lay=G.map.layers[k];if(!lay)return;const key=cx+','+cz;lay.broken=lay.broken||{};if(lay.broken[key])return;lay.broken[key]=true;const z0=new THREE.Matrix4().makeScale(0,0,0);if(lay.fm&&lay.fmIdx[key]!==undefined){lay.fm.setMatrixAt(lay.fmIdx[key],z0);lay.fm.instanceMatrix.needsUpdate=true;}const below=G.map.layers[k+1];if(below&&below.cm&&below.cmIdx[key]!==undefined){below.cm.setMatrixAt(below.cmIdx[key],z0);below.cm.instanceMatrix.needsUpdate=true;}
  if(lay.crack&&lay.crack[key])lay.crack[key].visible=false;
  /* line the hole: the slab between two floors is 5.6 m thick */if(below&&G.mats&&G.mats.ceilMat){const top=layerY(k)-0.06,bot=layerY(k+1)+WALL_H+0.12,h=top-bot,mx=(cx+0.5)*CELL,mz=(cz+0.5)*CELL;for(const [w,d,ox,oz] of [[CELL,0.2,0,-CELL/2],[CELL,0.2,0,CELL/2],[0.2,CELL,-CELL/2,0],[0.2,CELL,CELL/2,0]]){const sw=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),G.mats.ceilMat);sw.position.set(mx+ox,bot+h/2,mz+oz);sw.userData.own=true;G.scene.add(sw);}}
  const p=new THREE.Vector3((cx+0.5)*CELL,layerY(k),(cz+0.5)*CELL);if(!silent){Aud.impact(1,p);Aud.noise(0.8,0.5,p,{f:300});}G.fx.shake+=0.5;}
function vanRadioTick(){const want=!!(P.inVan&&G.state==='play'&&!P.dead);if(want&&!G.vanRadio){const e=Aud.play('amb_music',null,0.0001,{loop:true,noVar:true,lp:1400});if(e){G.vanRadio=e;Aud.radioClick();}}if(G.vanRadio){const c=Aud.ctx;const g=G.vanRadio.g.gain;g.setTargetAtTime(want?0.16:0.0001,c.currentTime,0.4);if(!want&&!(G.vanRadioOffT>0)){G.vanRadioOffT=G.t+2;}if(!want&&G.vanRadioOffT&&G.t>G.vanRadioOffT){try{G.vanRadio.s.stop();}catch(e){}G.vanRadio=null;G.vanRadioOffT=0;}if(want)G.vanRadioOffT=0;}}
function hazardTick(dt){vanRadioTick();if(!G.map||P.dead||P.hidden||P.inVan)return;const lay=G.map.layers[P.k];if(!lay)return;
  /* weak floor: stand on a cracked tile and it gives */const cx=Math.floor(P.pos.x/CELL),cz=Math.floor(P.pos.z/CELL);const key=cx+','+cz;lay.broken=lay.broken||{};lay.weakT=lay.weakT||{};
  if(lay.weak&&P.onGround&&!lay.broken[key]&&lay.weak.some(w=>w[0]===cx&&w[1]===cz)){const was=lay.weakT[key]||0;const now=was+dt*(P.sprint?2.2:P.crouch?0.5:1);lay.weakT[key]=now;if(was<0.25&&now>=0.25){Aud.noise(0.25,0.35,null,{f:500});Aud.tone(90,0.25,'square',0.12,null,{slide:50,lp:300});G.fx.shake+=0.2;if(S.set.subs)subtitle('[the floor creaks]');}
    if(now>=1.0){breakFloor(P.k,cx,cz,false);if(MP.on)(mpHost()?bcast({t:'ev',k:'floorbreak',l:P.k,cx,cz}):sendAct({k:'floorbreak',l:P.k,cx,cz}));const nk=P.k+1;P.k=nk;/* v290: a real fall, not a jump cut */P.fallThru=nk;P.fellFloor=true;P.pos.y-=0.2;P.vel.y=-2.5;P.onGround=false;toast('THE FLOOR GAVE WAY','big');G.fx.shake+=0.6;emitNoise(P.pos,nk,0.9,'impact');hintOnce('weak','Cracked tiles give way. Crouch across them, or go around. You just fell a floor, and everything down here heard it.');}}
  else if(lay.weakT[key])lay.weakT[key]=Math.max(0,lay.weakT[key]-dt*0.5);
  /* gas */const rid=roomAt(G.map,P.k,P.pos.x,P.pos.z);const room=lay.rooms.find(q=>q.id===rid);const inGas=!!(room&&room.gas);P.gas=clamp((P.gas||0)+(inGas?dt/3:-dt/2),0,1);if(inGas){P.gasHurtT=(P.gasHurtT||0)+dt;P.coughT=(P.coughT||0)-dt;if(P.coughT<=0){P.coughT=2.2+Math.random();Aud.noise(0.18,0.35,null,{f:700,type:'bandpass',q:1.2});Aud.noise(0.12,0.25,null,{f:1200,type:'bandpass',q:1.5});emitNoise(P.pos,P.k,0.45,'cough');G.fx.shake+=0.1;}if(P.gasHurtT>4&&!(P.gasTick>G.t-1)){P.gasTick=G.t;hurt(2,'gas');}if(!G.mission.gasHint){G.mission.gasHint=true;setTimeout(()=>toast('Gas. You are coughing, and coughing is loud. Get out of the green.','big'),400);}}else P.gasHurtT=0;
  /* live wires */for(const w of G.wires||[]){if(w.k!==P.k)continue;w.cool=Math.max(0,(w.cool||0)-dt);if(w.cool>0)continue;if(dist2(w.x,w.z,P.pos.x,P.pos.z)<0.6){w.cool=2;hurt(8,'wire');P.slow=1.6;if(P.hands)dropHands(true);G.fx.flicker=Math.max(G.fx.flicker,2);G.fx.glitch=Math.max(G.fx.glitch,0.6);Aud.tone(2600,0.12,'square',0.2,null,{slide:400});Aud.noise(0.3,0.5,null,{f:3000,type:'highpass'});emitNoise(P.pos,P.k,0.7,'impact');toast('LIVE WIRE');}}}
function wiresFx(dt){for(const w of G.wires||[]){w.t-=dt;if(w.t<=0){w.t=0.4+Math.random()*2.6;w.flash=0.12;if(w.k===P.k&&dist2(w.x,w.z,P.pos.x,P.pos.z)<160){const p=new THREE.Vector3(w.x,layerY(w.k)+1.3,w.z);Aud.noise(0.05,0.18,p,{f:4000,type:'highpass'});}}w.flash=Math.max(0,(w.flash||0)-dt);const on=w.flash>0;w.li.intensity=on?1.6:0;w.sp.visible=on;}}
const _signTex={};
function stairSign(txt,color,x,y,z){let tex=_signTex[txt];if(!tex){const c=document.createElement('canvas');c.width=256;c.height=96;const g=c.getContext('2d');g.fillStyle='rgba(6,10,8,0.85)';g.fillRect(4,10,248,76);g.strokeStyle=color;g.lineWidth=4;g.strokeRect(4,10,248,76);g.font='bold 44px Segoe UI, sans-serif';g.textAlign='center';g.fillStyle=color;g.shadowColor=color;g.shadowBlur=14;g.fillText(txt,128,64);tex=new THREE.CanvasTexture(c);_signTex[txt]=tex;}
  const sp=new THREE.Sprite(new THREE.SpriteMaterial({map:tex,transparent:true,depthWrite:false,fog:false}));sp.scale.set(1.9,0.72,1);sp.position.set(x,y,z);sp.renderOrder=50;sp.userData.own=true;return sp;}
/* ================= ARCHITECTURE KIT (v140) =================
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
function archMat(src,pal){const c=G.archMats||(G.archMats={});if(c[src.uuid])return c[src.uuid];const m=src.clone(),n=src.name;m.userData={};propDetail(m);/* a clone does not carry the detail shader */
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
function clearScene(){if(G.vanRadio){try{G.vanRadio.s.stop();}catch(e){}G.vanRadio=null;}G.ghosts=[];G.wires=[];G.gasRooms=[];if(G.scene){G.scene.traverse(o=>{if(o.geometry&&o.userData.own)o.geometry.dispose();if(o.isInstancedMesh)o.dispose();});}G.archMats={};G.composer=null;G.lightning=null;G.crLights=[];G.scene=new THREE.Scene();if(S.set.gfx>=1)G.scene.environment=envTex();G.objs=[];G.objById={};G.creatures=[];G.doors={};G.lights=[];G.lightPool=[];G.props=[];G.docs=[];G.avatars={};G.pings=[];G.markers=[];G.flareObjs=[];G.lamps={};G.elevator=null;}
function buildWorld(map){
  camUnshift();clearScene();const sc=G.scene,pal=map.loc.pal;G.vl=[];G.xl=[];for(let i=0;i<8;i++){const l=new THREE.PointLight(0xffffff,0,1,2);sc.add(l);G.xl.push(l);}G.avSpots=[];for(let i=0;i<3;i++){const sp=new THREE.SpotLight(0xfff0d0,0,20,0.45,0.5,1.4);sp.userData.free=true;sc.add(sp);sc.add(sp.target);G.avSpots.push(sp);}const adrop=Assets.g.kit?(ARCH_DROP[archStyle(map)[4]]||0):0;
  const fogC=new THREE.Color(pal.ceil).multiplyScalar(0.3).lerp(new THREE.Color(0x04070c),0.55);sc.background=fogC;sc.fog=new THREE.FogExp2(fogC.getHex(),(S.set.gfx>=1?0.026:0.038)*(map.loc.fog||1));
  const dk=map.loc.dark?0.45:1;sc.add(new THREE.AmbientLight(0x8090a8,0.16*dk));const hemi=new THREE.HemisphereLight(0x223040,0x120c08,0.22*dk);sc.add(hemi);G.hemi=hemi;
  const ltex=map.loc.tex||{};disposeSurf(G.wallTex);disposeSurf(G.floorTex);disposeSurf(G.ceilTex);const wallTex=G.wallTex=mkWallTex(ltex.wall||'block',pal.wall,map.seed),floorTex=G.floorTex=mkFloorTex(ltex.floor||'tiles',pal.floor,map.seed),ceilTex=G.ceilTex=mkFloorTex('ceil',pal.ceil,map.seed,true),yardTex=mkTex('concrete','#1a1c1e');
  const surfMat=(t,metal)=>new THREE.MeshStandardMaterial({map:t.map,normalMap:t.normalMap,roughnessMap:t.roughnessMap,roughness:1,metalness:metal,side:THREE.DoubleSide});
  const wallMat=surfMat(wallTex,wallTex.metal),floorMat=surfMat(floorTex,Math.max(floorTex.metal,map.loc.wet?0.1:0)),ceilMat=surfMat(ceilTex,0),trimMat=new THREE.MeshStandardMaterial({color:pal.trim,roughness:0.6,metalness:0.3});
  G.mats={wallMat,floorMat,ceilMat,trimMat};enhanceSurf(wallMat,{wall:true,su:2*WALL_H,sv:WALL_H,dep:wallTex.dep});enhanceSurf(floorMat,{su:FLOOR_S,sv:FLOOR_S,dep:floorTex.dep,wet:!!map.loc.wet});enhanceSurf(ceilMat,{su:FLOOR_S,sv:FLOOR_S,dep:ceilTex.dep});
  const wallGeo=new THREE.BoxGeometry(1,WALL_H,0.24),tileGeo=new THREE.BoxGeometry(CELL,0.12,CELL),trimGeo=new THREE.BoxGeometry(1,0.12,0.3);
  const m4=new THREE.Matrix4(),q=new THREE.Quaternion(),v3=new THREE.Vector3(),s3=new THREE.Vector3(1,1,1),e=new THREE.Euler();
  for(let k=0;k<map.L;k++){const lay=map.layers[k],y=layerY(k);const grp=new THREE.Group();grp.name='layer'+k;sc.add(grp);lay.grp=grp;
    const walls=lay.walls.filter(w=>!w.win);
    const wm=new THREE.InstancedMesh(wallGeo,wallMat,walls.length);wm.castShadow=true;wm.receiveShadow=true;
    const tm=new THREE.InstancedMesh(trimGeo,trimMat,walls.length);
    walls.forEach((w,i)=>{v3.set(w.x,y+WALL_H/2,w.z);e.set(0,w.rot===1?Math.PI/2:0,0);q.setFromEuler(e);s3.set(w.len,1,1);m4.compose(v3,q,s3);wm.setMatrixAt(i,m4);v3.y=y+0.06;m4.compose(v3,q,s3);tm.setMatrixAt(i,m4);});
    grp.add(wm);if(!Assets.g.kit)grp.add(tm);
    const fl=[],ce=[];
    for(let z=0;z<map.H;z++)for(let x=0;x<map.W;x++){const c=lay.cells[z*map.W+x];if(c===T_VOID||c===T_STAIR)continue;if(c===T_YARD)continue;fl.push([x,z]);if(c!==T_ELEV)ce.push([x,z]);}
    const fm=new THREE.InstancedMesh(tileGeo,floorMat,fl.length);fm.receiveShadow=true;lay.fm=fm;lay.fmIdx={};fl.forEach((c,i)=>{lay.fmIdx[c[0]+','+c[1]]=i;v3.set((c[0]+0.5)*CELL,y-0.06,(c[1]+0.5)*CELL);q.identity();s3.set(1,1,1);m4.compose(v3,q,s3);fm.setMatrixAt(i,m4);});grp.add(fm);
    if(lay.guide&&lay.guide.length>1){const gcol=[0x7ddc7d,0xffd27a,0x8fb6ff,0xff8fb0,0xc8ff8f][k%5];const gmat=new THREE.MeshBasicMaterial({color:gcol,transparent:true,opacity:0.3,depthWrite:false});const gg=lay.guide;for(let i=0;i<gg.length-1;i++){const a=gg[i],b=gg[i+1];const dx=b.x-a.x,dz=b.z-a.z;const len=Math.hypot(dx,dz);if(len<0.05)continue;const sm=new THREE.Mesh(new THREE.BoxGeometry(0.2,0.012,len+0.2),gmat);sm.position.set((a.x+b.x)/2,y+0.006,(a.z+b.z)/2);sm.rotation.y=Math.atan2(dx,dz);sm.renderOrder=2;sm.userData.own=true;grp.add(sm);}}
    for(const r of lay.rooms){if(r.safe)grp.add(stairSign('REST · SAFE ROOM','#9fc08a',r.cx,y+2.55,r.cz));}
    const cm=new THREE.InstancedMesh(tileGeo,ceilMat,ce.length);lay.cm=cm;lay.cmIdx={};ce.forEach((c,i)=>{lay.cmIdx[c[0]+','+c[1]]=i;v3.set((c[0]+0.5)*CELL,y+WALL_H+0.06,(c[1]+0.5)*CELL);q.identity();m4.compose(v3,q,s3);cm.setMatrixAt(i,m4);});grp.add(cm);
    /* windows */
    for(const w of lay.walls.filter(w=>w.win)){const wf=Assets.clone('props','window_frame');wf.position.set(w.x,y,w.z);wf.rotation.y=w.rot===1?Math.PI/2:0;grp.add(wf);
      /* solid dark backing behind glass (the void) */const back=new THREE.Mesh(new THREE.PlaneGeometry(1.4,3.4),new THREE.MeshBasicMaterial({color:0x000000,side:THREE.DoubleSide}));back.position.set(w.x,y+1.7,w.z);back.rotation.y=w.rot===1?Math.PI/2:0;const win=map.windows.find(v=>v.k===k&&Math.abs(v.x-w.x)<0.01&&Math.abs(v.z-w.z)<0.01);if(win){back.position.x+=win.nx*1.1;back.position.z+=win.nz*1.1;}grp.add(back);w.backing=back;}
    /* doors */
    for(const d of lay.doors){if(d.blast)continue;const g=new THREE.Group();const panel=Assets.clone('props','door');g.add(panel);const frame=Assets.clone('props','doorframe');
      if(d.rot===1){g.position.set(d.x,y,d.z-DOOR_W/2+0.05);frame.position.set(d.x,y,d.z-DOOR_W/2+0.05);frame.rotation.y=-Math.PI/2;d.baseRot=-Math.PI/2;}else{g.position.set(d.x-DOOR_W/2+0.05,y,d.z);frame.position.set(d.x-DOOR_W/2+0.05,y,d.z);d.baseRot=0;}
      g.rotation.y=d.baseRot;grp.add(g);grp.add(frame);d.mesh=g;G.doors[d.id]=d;}
    /* elevator cab */
    if(map.elev){const el=Assets.clone('props','elevator');el.position.set(map.elev.wx,y,map.elev.wz);el.rotation.y=Math.PI/2;grp.add(el);}
    /* lamps */
    for(const l of map.lights.filter(l=>l.k===k)){const lm=Assets.clone('props','lamp');lm.position.set(l.x,y+WALL_H-adrop,l.z);lm.rotation.y=Math.random()<0.5?0:Math.PI/2;grp.add(lm);let tube=null;lm.traverse(m=>{if(m.isMesh&&m.material&&m.material.name==='p_tube'){m.material=m.material.clone();tube=m.material;}});l.mesh=lm;l.tube=tube;const gs=glowSprite(pal.light,2.6,0.42);gs.position.set(l.x,y+WALL_H-0.35-adrop,l.z);grp.add(gs);l.glow=gs;
      const em=Assets.clone('props','lamp_emergency');em.position.set(l.x+0.8,y+WALL_H-adrop,l.z);em.visible=false;grp.add(em);l.emesh=em;const eg=glowSprite(0xff2010,1.8,0);eg.position.set(l.x+0.8,y+WALL_H-0.25,l.z);eg.visible=false;grp.add(eg);l.eglow=eg;G.lamps[l.id]=l;G.lights.push(l);}
    /* vents */
    for(const v of map.vents.filter(v=>v.k===k)){const vm=Assets.clone('props','vent');vm.position.set(v.x,y+WALL_H-0.02,v.z);grp.add(vm);v.mesh=vm;}
    /* stairs rails + ramp */
    for(const st of map.stairs.filter(s=>s.k===k)){const len=Math.hypot(3*CELL,LAYER_GAP);const ramp=new THREE.Mesh(new THREE.BoxGeometry(CELL-0.5,0.3,len),floorMat);ramp.receiveShadow=true;ramp.castShadow=true;
      const cx=st.x*CELL+CELL/2+st.dx*CELL,cz=st.z*CELL+CELL/2+st.dz*CELL;ramp.position.set(cx,y-LAYER_GAP/2-0.15,cz);const yaw=Math.atan2(st.dx,st.dz);ramp.rotation.order='YXZ';ramp.rotation.y=yaw;ramp.rotation.x=Math.atan2(LAYER_GAP,3*CELL);sc.add(ramp);if(Assets.g.kit){/* real steps over the ramp the player actually walks on */ramp.position.y-=0.32;const sa=[];for(let i=0;i<40;i++){const d=0.45*(i+0.5)-9;sa.push(cx+st.dx*d,y-0.225*(i+0.5),cz+st.dz*d,yaw,CELL-0.5,2.2);}archInstances('a_step',sa,pal,sc,false);}sc.add(stairSign('▼ DOWN','#9fc08a',(st.x-st.dx+0.5)*CELL,y+2.55,(st.z-st.dz+0.5)*CELL));sc.add(stairSign('▲ UP','#f2a33a',(st.x+st.dx*3+0.5)*CELL,layerY(k+1)+2.55,(st.z+st.dz*3+0.5)*CELL));
      for(const s of [-1,1]){const rail=Assets.clone('props','stairs_rail');rail.position.set(cx+Math.cos(yaw)*s*(CELL/2-0.35),y-LAYER_GAP/2+0.1,cz-Math.sin(yaw)*s*(CELL/2-0.35));rail.rotation.order='YXZ';rail.rotation.y=yaw;rail.rotation.x=Math.atan2(LAYER_GAP,3*CELL);sc.add(rail);}
      /* end walls to close the shaft top opening above the lower layer exit */}
    /* props */
    for(const p of map.props.filter(p=>p.k===k)){if(PHYS_PROPS[p.n]){spawnObj({kind:'prop',prop:p.n,x:p.x,z:p.z,k,id:p.id,yaw:p.rot});continue;}const pm=Assets.clone('props',p.n);pm.position.set(p.x,y,p.z);pm.rotation.y=p.rot;pm.traverse(m=>{if(m.isMesh&&m.material&&/^k_(wall|wall_d|trim|floor|ceil)$/.test(m.material.name))m.material=archMat(m.material,pal);});grp.add(pm);p.mesh=pm;G.props.push(p);if(p.vend){grp.add(stairSign('VEND · FEED IT LOOT','#c9c4b6',p.x,y+2.45,p.z));const vl=xLight(0x5fd3c4,0.5,5,2,k);vl.position.set(p.x,y+1.6,p.z);}}
    buildDecals(map,k,lay,grp,y);buildHazards(map,k,lay,grp,y);buildArch(map,k,lay,grp,y);
    /* docs */
    for(const d of map.docs.filter(d=>d.k===k)){const dm=Assets.clone('loot','map');dm.position.set(d.x,y+0.02,d.z);dm.rotation.y=Math.random()*TAU;dm.scale.set(1.6,1.6,1.6);grp.add(dm);d.mesh=dm;G.docs.push(d);}
  }
  /* yard */
  {const yg=new THREE.Mesh(new THREE.PlaneGeometry(map.W*CELL+80,60),new THREE.MeshStandardMaterial({map:yardTex,roughness:1}));yardTex.repeat.set(20,8);yg.rotation.x=-Math.PI/2;yg.position.set(map.W*CELL/2,-0.02,map.H*CELL+10);yg.receiveShadow=true;sc.add(yg);
    for(const [x,z] of [[map.van.x-9,map.van.z+2],[map.van.x+9,map.van.z+2]]){const lp=Assets.clone('props','lamppost');lp.position.set(x,0,z);sc.add(lp);const pl=new THREE.PointLight(0xffe0b0,1.7,24,2);pl.position.set(x,3.4,z-0.3);sc.add(pl);const lg=glowSprite(0xffe0b0,3.2,0.5);lg.position.set(x,3.42,z-0.2);sc.add(lg);}
    /* roof slab */const roof=new THREE.Mesh(new THREE.BoxGeometry(map.W*CELL,0.4,(map.H-2)*CELL),ceilMat);roof.position.set(map.W*CELL/2,WALL_H+0.35,(map.H-2)*CELL/2);sc.add(roof);
    /* blast door */const bd=Assets.clone('props','blastdoor');bd.position.set(map.exit.x,0,map.exit.z);sc.add(bd);map.exit.mesh=bd;G.doors.exit=map.exit;
    /* hatch */const hm=Assets.clone('props','vent');hm.position.set(map.hatch.x,0.02,map.hatch.z);hm.rotation.x=Math.PI;sc.add(hm);map.hatch.mesh=hm;
    /* generator */const gm=Assets.clone('props','generator');gm.position.set(map.gen.x,layerY(map.gen.k),map.gen.z);gm.rotation.y=Math.PI/2;map.layers[map.gen.k].grp.add(gm);map.gen.mesh=gm;map.layers[map.gen.k].addCol({x0:map.gen.x-0.45,x1:map.gen.x+0.45,z0:map.gen.z-0.75,z1:map.gen.z+0.75,prop:{n:'generator'},h:1.1});
    /* van */const vp=mkVan(),van=vp.van;van.position.set(map.van.x,0,map.van.z);van.scale.setScalar(1.35);sc.add(van);G.vanDoors=vp.doors;for(const dd of vp.doors)dd.rotation.y=vanLocked()?0:dd.userData.openY;G.van=van;
    const vl=new THREE.PointLight(0xffd9a0,1.8,12,2);vl.position.set(map.van.x,2.9,map.van.z-1.6);sc.add(vl);const vg=glowSprite(0xffd9a0,2.6,0.35);vg.position.set(map.van.x,3.05,map.van.z-1.6);sc.add(vg);
    G.vanZone={x0:map.van.x-1.35,x1:map.van.x+1.35,z0:map.van.z-4.6,z1:map.van.z+0.75,y0:0.3,y1:3.4};
    const lay0=map.layers[0];lay0.addCol({x0:map.van.x-1.65,x1:map.van.x-1.42,z0:map.van.z-3.95,z1:map.van.z+3.95,wall:true});lay0.addCol({x0:map.van.x+1.42,x1:map.van.x+1.65,z0:map.van.z-3.95,z1:map.van.z+3.95,wall:true});lay0.addCol({x0:map.van.x-1.6,x1:map.van.x+1.6,z0:map.van.z+0.75,z1:map.van.z+3.95,wall:true});
    lay0.addCol({x0:map.van.x-1.42,x1:map.van.x+1.42,z0:map.van.z-3.95,z1:map.van.z+0.75,prop:{n:'vanfloor'},h:0.67,step:true});lay0.addCol({x0:map.van.x-1.5,x1:map.van.x+1.5,z0:map.van.z-4.15,z1:map.van.z-3.9,wall:true,vanLock:true});
    /* rain */if(S.set.gfx>=1){const n=900,pos=new Float32Array(n*3);for(let i=0;i<n;i++){let rx,rz,tr=0;/* only where there is no roof */do{rx=map.van.x-20+Math.random()*40;rz=map.van.z-14+Math.random()*30;const cx=Math.floor(rx/CELL),cz=Math.floor(rz/CELL);const t=(cx>=0&&cz>=0&&cx<map.W&&cz<map.H)?lay0.cells[cz*map.W+cx]:T_VOID;if(t===T_VOID||t===T_YARD)break;}while(++tr<40);if(tr>=40){rx=map.van.x+Math.random()*8-4;rz=map.van.z+Math.random()*8-4;}pos[i*3]=rx;pos[i*3+1]=Math.random()*10;pos[i*3+2]=rz;}const rg=new THREE.BufferGeometry();rg.setAttribute('position',new THREE.BufferAttribute(pos,3));G.rain=new THREE.Points(rg,new THREE.PointsMaterial({color:0x8899aa,size:0.06,transparent:true,opacity:0.5}));sc.add(G.rain);}
  }
  /* dust motes: soft round specks that hang in the world, drift and tumble, and light up inside the flashlight beam */
  {const n=S.set.gfx>=2?1500:750,pos=new Float32Array(n*3),rnd=new Float32Array(n*3);for(let i=0;i<n;i++){pos[i*3]=Math.random()*10;pos[i*3+1]=Math.random()*4;pos[i*3+2]=Math.random()*10;rnd[i*3]=Math.random();rnd[i*3+1]=Math.random();rnd[i*3+2]=Math.random();}
   const dg=new THREE.BufferGeometry();dg.setAttribute('position',new THREE.BufferAttribute(pos,3));dg.setAttribute('aRnd',new THREE.BufferAttribute(rnd,3));
   G.dustU={uT:{value:0},uCam:{value:new THREE.Vector3()},uDir:{value:new THREE.Vector3(0,0,-1)},uBeam:{value:0},uPx:{value:600},uCol:{value:new THREE.Color(pal.light).lerp(new THREE.Color(0xe6dcc6),0.65)}};
   G.dust=new THREE.Points(dg,new THREE.ShaderMaterial({uniforms:G.dustU,transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,
    vertexShader:'attribute vec3 aRnd;uniform float uT,uBeam,uPx;uniform vec3 uCam,uDir;varying float vA;void main(){vec3 box=vec3(10.,4.,10.);vec3 p=position;p.y-=uT*(0.010+aRnd.x*0.018);p.x+=sin(uT*(0.11+aRnd.y*0.13)+aRnd.z*40.)*0.35+uT*0.012;p.z+=cos(uT*(0.09+aRnd.x*0.12)+aRnd.y*40.)*0.35;p=mod(p-uCam+box*0.5,box)-box*0.5+uCam;vec4 mv=modelViewMatrix*vec4(p,1.);float d=-mv.z;float cone=smoothstep(0.86,0.985,dot(normalize(p-uCam),uDir))*uBeam;float size=(0.011+aRnd.z*aRnd.z*0.03)*(1.+cone*0.5);gl_PointSize=clamp(size*uPx/max(d,0.2),1.,22.);float tw=0.65+0.35*sin(uT*(0.5+aRnd.y*1.6)+aRnd.x*30.);vA=(0.14+0.6*cone)*smoothstep(0.25,0.9,d)*(1.-smoothstep(3.2,5.,d))*tw;gl_Position=projectionMatrix*mv;}',
    fragmentShader:'uniform vec3 uCol;varying float vA;void main(){vec2 c=gl_PointCoord-0.5;float r=dot(c,c)*4.;float a=exp(-r*3.2)*(1.-smoothstep(0.75,1.,r));gl_FragColor=vec4(uCol,vA*a);}'}));G.dust.frustumCulled=false;sc.add(G.dust);}
  /* light pool */
  for(let i=0;i<(S.set.gfx>=2?12:7);i++){const pl=new THREE.PointLight(pal.light,0,16,2);sc.add(pl);G.lightPool.push(pl);}
  G.shadowLamp=new THREE.PointLight(pal.light,0,16,2);G.shadowLamp.castShadow=S.set.gfx>=3;G.shadowLamp.shadow.mapSize.set(512,512);G.shadowLamp.shadow.bias=-0.004;sc.add(G.shadowLamp);
  G.crLights=[];for(let i=0;i<4;i++){const pl=new THREE.PointLight(0xffffff,0,6,2);sc.add(pl);G.crLights.push(pl);}G.glowPool=[];for(let i=0;i<(S.set.gfx>=2?6:4);i++){const pl=new THREE.PointLight(0xffffff,0,4,2);sc.add(pl);G.glowPool.push(pl);}
  G.lightning=new THREE.DirectionalLight(0xdde8ff,0);G.lightning.position.set(30,60,10);sc.add(G.lightning);G.lightningT=8+Math.random()*20;G.flashSeq=0;
  /* flashlight */
  const fl=ensureFlash();fl.castShadow=S.set.gfx>=2;sc.add(G.cam);
  if(!G.vm){const vm=new THREE.Group();const glove=new THREE.MeshStandardMaterial({color:0x2a2825,roughness:0.9});const met=new THREE.MeshStandardMaterial({color:0x5a5c60,roughness:0.4,metalness:0.7});const suit=new THREE.MeshStandardMaterial({color:COS.color[S.cos.color||0],roughness:0.85});
    const add=(g,m,p,r)=>{const o=new THREE.Mesh(g,m);o.position.set(p[0],p[1],p[2]);if(r)o.rotation.set(r[0],r[1],r[2]);vm.add(o);return o;};
    const vn=Assets.g.kit&&Assets.g.kit.scene.getObjectByName('vm_arm');
    if(vn){const o=vn.clone();o.position.set(0,0,0);o.rotation.set(0,0,0);o.traverse(m=>{if(m.isMesh&&m.material&&m.material.name==='kx_vm_fab_suit'){m.material=m.material.clone();m.material.userData={};m.material.color.setHex(COS.color[S.cos.color||0]);propDetail(m.material);}});vm.add(o);}else{
    add(new THREE.BoxGeometry(0.09,0.1,0.15),glove,[0,0,0]);for(let i=0;i<4;i++)add(new THREE.BoxGeometry(0.018,0.065,0.022),glove,[-0.033+i*0.022,-0.015,-0.075],[-1.25,0,0]);add(new THREE.BoxGeometry(0.02,0.06,0.02),glove,[0.052,0.015,-0.02],[0,0,-0.7]);
    add(new THREE.BoxGeometry(0.07,0.03,0.05),new THREE.MeshStandardMaterial({color:0x7a5c25,roughness:0.9}),[0,0.05,0.02]);
    add(new THREE.CylinderGeometry(0.06,0.066,0.1,8),suit,[0,-0.01,0.12],[Math.PI/2,0,0]);add(new THREE.CylinderGeometry(0.05,0.062,0.34,8),suit,[0,-0.01,0.33],[Math.PI/2,0,0]);add(new THREE.CylinderGeometry(0.064,0.064,0.02,8),new THREE.MeshStandardMaterial({color:0xbdbd9a,emissive:0x444430}),[0,-0.01,0.2],[Math.PI/2,0,0]);
    add(new THREE.CylinderGeometry(0.03,0.03,0.24,10),met,[0,0.005,-0.05],[Math.PI/2,0,0]);add(new THREE.CylinderGeometry(0.046,0.032,0.06,10),met,[0,0.005,-0.2],[Math.PI/2,0,0]);for(let i=0;i<3;i++)add(new THREE.CylinderGeometry(0.032,0.032,0.012,10),glove,[0,0.005,0.0+i*0.035],[Math.PI/2,0,0]);
    }const lensM=new THREE.MeshBasicMaterial({color:0xfff2c8});add(new THREE.CircleGeometry(vn?0.032:0.04,18),lensM,[0,0.005,vn?-0.2418:-0.231],[0,Math.PI,0]);G.vmLens=lensM;
    vm.position.set(0.3,-0.24,-0.42);vm.rotation.set(0.06,-0.18,0.12);vm.traverse(m=>{if(m.isMesh){m.castShadow=false;m.receiveShadow=false;m.frustumCulled=false;}});G.cam.add(vm);G.vm=vm;}G.vm.visible=true;
  if(!G.beam){const bg=new THREE.ConeGeometry(1.5,7.5,24,1,true);bg.translate(0,-3.75,0);bg.rotateX(Math.PI/2);G.beam=new THREE.Mesh(bg,new THREE.MeshBasicMaterial({color:0xfff0c0,transparent:true,opacity:0.035,blending:THREE.AdditiveBlending,depthWrite:false,side:THREE.DoubleSide,fog:false}));G.beam.position.set(0.18,-0.14,0.1);G.beam.rotation.y=0.012;G.cam.add(G.beam);G.fill=new THREE.PointLight(0xffe8d0,0.2,7,2);G.cam.add(G.fill);}G.beam.visible=true;
  /* items */
  for(const it of map.items)spawnObj({kind:'item',tpl:it.tpl,value:it.value,x:it.x,z:it.z,k:it.k,id:it.id,yaw:it.rot});
  {const rc=mulberry((map.seed||1)*13+77);const k=Math.min(map.L-1,rc()<0.6?0:1);const rooms=map.layers[k].rooms.filter(r=>r.type!=='hall'&&r.type!=='vault');if(rooms.length){const r=rooms[Math.floor(rc()*rooms.length)];const o=spawnObj({kind:'item',special:'camera',tpl:-1,value:0,x:r.cx+(rc()-0.5)*2,z:r.cz+(rc()-0.5)*2,k,id:'cam0',yaw:rc()*TAU});o.name='Polaroid';}}
  /* objective placeables */
  placeObjective(map);attachComposer();
}
function placeObjective(map){const o=G.mission.objective,dr=map.deepRoom,y=layerY(dr.k),grp=map.layers[dr.k].grp;
  if(o.id==='researcher'){const c=Assets.clone('props','corpse');c.position.set(dr.cx,y,dr.cz);c.rotation.y=Math.random()*TAU;grp.add(c);spawnObj({kind:'item',tpl:-1,special:'tag',value:0,x:dr.cx+0.6,z:dr.cz+0.4,k:dr.k,id:'objtag'});}
  else if(o.id==='drive'){const t=Assets.clone('props','terminal');t.position.set(dr.cx,y,dr.cz+1);grp.add(t);map.specials.terminal={x:dr.cx,z:dr.cz+1,k:dr.k,prog:0,done:false};map.layers[dr.k].addCol({x0:dr.cx-0.3,x1:dr.cx+0.3,z0:dr.cz+0.75,z1:dr.cz+1.25,prop:{n:'terminal'},h:1.2});}
  else if(o.id==='samples'){const s=Assets.clone('props','sample_station');s.position.set(dr.cx,y,dr.cz);grp.add(s);for(let i=0;i<3;i++){const r=pick(map.layers[Math.max(0,dr.k-Math.floor(Math.random()*2))].rooms);spawnObj({kind:'item',tpl:1,value:300,x:r.cx+Math.random()*2-1,z:r.cz+Math.random()*2-1,k:r.k,id:'sample'+i});}}
  else if(o.id==='beacon'){const b=Assets.clone('props','beacon');b.position.set(dr.cx,y,dr.cz);grp.add(b);map.specials.beacon={x:dr.cx,z:dr.cz,k:dr.k,prog:0,done:false};}
  else if(o.id==='artifact'){spawnObj({kind:'item',tpl:o.tpl,value:o.value,x:dr.cx,z:dr.cz,k:dr.k,id:'artifact'});}
  else if(o.id==='survivor'){const sv=spawnObj({kind:'item',tpl:-1,special:'survivor',value:0,x:dr.cx+0.4,z:dr.cz-0.3,k:dr.k,id:'survivor'});sv.name=o.who||'the recruit';}
  else if(o.id==='evidence'){const rng=mulberry((G.mission.seed^0x77)>>>0),ev=[];for(let i=0;i<3;i++){const k=Math.min(map.L-1,Math.round(i*(map.L-1)/2));const all=map.layers[k].rooms,rooms=all.filter(r=>r.type!=='hall'&&!r.safe&&!ev.some(e=>e.k===k&&e.room===r.id));const r=rooms.length?rooms[Math.floor(rng()*rooms.length)]:all[Math.floor(rng()*all.length)];const x=r.cx+(rng()-0.5)*1.6,z=r.cz+(rng()-0.5)*1.6;const c=Assets.clone('props','corpse');c.position.set(x,layerY(k),z);c.rotation.y=rng()*TAU;map.layers[k].grp.add(c);ev.push({i,x,z,k,room:r.id,done:false});}map.specials.evidence=ev;const cam=G.objById.cam0;if(cam){cam.shots=10;cam.name='Polaroid (10)';}}
  else if(o.id==='breakers'){const rng=mulberry((G.mission.seed^0x91)>>>0),br=[],pn=Assets.g.kit&&Assets.g.kit.scene.getObjectByName('np_breaker')?'breaker':'terminal';for(let k=0;k<map.L;k++){const all=map.layers[k].rooms,rooms=all.filter(r=>r.type!=='hall'&&r.type!=='vault'&&!r.safe);const r=rooms.length?rooms[Math.floor(rng()*rooms.length)]:all[0];const x=r.cx-0.9,z=r.cz+0.9;const bm=Assets.clone('props',pn);bm.position.set(x,layerY(k),z);bm.rotation.y=Math.floor(rng()*4)*Math.PI/2;map.layers[k].grp.add(bm);map.layers[k].addCol({x0:x-0.32,x1:x+0.32,z0:z-0.32,z1:z+0.32,prop:{n:'breaker'},h:1.6});br.push({i:k,x,z,k,done:false});}map.specials.breakers=br;/* the site is on emergency lighting until you fix it */for(const l of G.lights)if(!l.dead){l.on=false;l.emerg=true;}}
  else if(o.id==='signal')placeSignal(map);
}
function placeSignal(map){const rng=mulberry((G.mission.seed^0x51)>>>0);const sg={gens:[],order:[],next:0,term:null,done:false,known:false};const nk=Math.min(4,map.L);
  for(let k=0;k<nk;k++){const all=map.layers[k].rooms;const rooms=k===0?all.slice(1):all;const r=rooms[Math.floor(rng()*rooms.length)]||all[0];const y=layerY(k);const g=Assets.clone('props','generator');g.position.set(r.cx+1.2,y,r.cz);g.rotation.y=rng()*TAU;map.layers[k].grp.add(g);map.layers[k].addCol({x0:r.cx+0.6,x1:r.cx+1.8,z0:r.cz-0.6,z1:r.cz+0.6,prop:{n:'generator'},h:1.4});
    const lamp=xLight(0xff3020,1.2,7,2,k);lamp.position.set(r.cx+1.2,y+1.2,r.cz);sg.gens.push({i:k,x:r.cx+1.2,z:r.cz,k,on:true,mesh:g,lamp});}
  const order=sg.gens.map((g,i)=>i);for(let i=order.length-1;i>0;i--){const j=Math.floor(rng()*(i+1));[order[i],order[j]]=[order[j],order[i]];}sg.order=order;
  const sr=map.layers[0].rooms[0];const t=Assets.clone('props','terminal');t.position.set(sr.cx-1.2,layerY(0),sr.cz+0.5);map.layers[0].grp.add(t);map.layers[0].addCol({x0:sr.cx-1.5,x1:sr.cx-0.9,z0:sr.cz+0.25,z1:sr.cz+0.75,prop:{n:'terminal'},h:1.2});sg.term={x:sr.cx-1.2,z:sr.cz+0.5,k:0,read:false};
  map.specials.sig=sg;}
function sigFloor(k){return k===0?'Ground':'B'+k;}
function sigReveal(){const sg=G.map.specials&&G.map.specials.sig;if(!sg)return;sg.known=true;if(sg.term)sg.term.read=true;const names=sg.order.map(i=>sigFloor(sg.gens[i].k));toast('TERMINAL — shutdown order: '+names.join(' → '),'big');Aud.ui('ok');updateObjHud();}
function doSigTerm(){sigReveal();if(MP.on){if(mpHost())bcast({t:'ev',k:'sigorder'});else sendAct({k:'sigterm'});}}
function doSigGen(g){if(mpHost())sigGenHost(g.i,P.id);else sendAct({k:'siggen',i:g.i});}
function sigApply(gensOn,next,done){const sg=G.map.specials&&G.map.specials.sig;if(!sg)return;sg.gens.forEach((g,i)=>{const on=!!gensOn[i];if(g.on!==on){g.on=on;if(g.lamp)g.lamp.color.setHex(on?0xff3020:0x203020);if(g.lamp)g.lamp.intensity=on?1.2:0.35;}});sg.next=next;sg.done=!!done;updateObjHud();}
/* ================= PHYSICS OBJECTS ================= */
/* ---- van v250 ---- */
function mkVan(){const doors=[];let van;const nv=!!(Assets.g.kit&&Assets.g.kit.scene.getObjectByName('nv_van'));
  if(nv){van=Assets.clone('kit','nv_van');for(const [n,x,oy] of [['nv_door_l',-0.99,2.0],['nv_door_r',0.99,-2.0]]){const d=Assets.clone('kit',n);d.position.set(x,0,-2.93);d.userData.openY=oy;van.add(d);doors.push(d);}}
  else{van=Assets.clone('van','Van');for(const dn of ['Door_L','Door_R']){const dd=Assets.clone('van',dn),src=Assets.node('van',dn);dd.position.copy(src.position);const q=src.quaternion;let oy=2*Math.atan2(q.y,q.w);if(oy>Math.PI)oy-=2*Math.PI;if(oy<-Math.PI)oy+=2*Math.PI;dd.userData.openY=oy;dd.rotation.set(0,0,0);van.add(dd);doors.push(dd);}}
  return {van,doors,nv};}
/* ---- play v310: new jobs, the van's fittings ---- */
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
/* ---- lights v300: a light that is only a record; cullFloors lends it one of the eight real ones ---- */
function ensureFlash(){if(!G.flash){const fl=new THREE.SpotLight(0xfff2d8,0,26,0.45,0.65,1.6);fl.shadow.bias=-0.002;fl.position.set(0.18,-0.12,0.1);fl.target.position.set(0.05,-0.15,-4);G.cam.add(fl);G.cam.add(fl.target);G.flash=fl;}const fl=G.flash,sz=S.set.gfx>=3?2048:1024;if(fl.shadow.mapSize.x!==sz){fl.shadow.mapSize.set(sz,sz);if(fl.shadow.map){fl.shadow.map.dispose();fl.shadow.map=null;}}return fl;}
function xLight(c,i,d,dec,k){const l=new THREE.PointLight(c,i,d,dec);l.userData.k=k;(G.vl||(G.vl=[])).push(l);return l;}
function spawnObj(d){const o={id:d.id||('o'+Math.random().toString(36).slice(2,8)),kind:d.kind,tpl:d.tpl,special:d.special,prop:d.prop,value:d.value||0,p:new THREE.Vector3(d.x,d.y!==undefined?d.y:groundY(G.map,d.k,d.x,d.z),d.z),v:new THREE.Vector3(),k:d.k,yaw:d.yaw||0,spin:0,held:null,holders:[],onGround:false,sleep:false,broken:false,inVan:false,net:null,lastImpact:0,vanT:0};
  let mname='generic',lib='loot';
  if(d.kind==='prop'){mname=d.prop;lib='props';const pp=PHYS_PROPS[d.prop];o.r=pp.r;o.h=pp.h;o.mass=pp.mass;o.noise=pp.noise;o.sz=2;}
  else if(d.special==='tag'){mname='tag';o.r=0.1;o.h=0.1;o.mass=0.1;o.sz=0;o.name='Researcher\'s Tag';o.ic='🏷';}
  else if(d.special==='survivor'){mname='generic';o.r=0.45;o.h=0.5;o.mass=13;o.sz=2;o.name='the recruit';o.ic='🧍';o.rar=4;}
  else if(d.special==='flare'){mname='vial';o.r=0.05;o.h=0.12;o.mass=0.3;o.sz=0;}
  else if(d.special==='camera'){mname='camera_w';o.r=0.12;o.h=0.14;o.mass=0.8;o.sz=1;o.shots=6;o.ic='📸';o.rar=3;}
  else{const t=ITEMS[d.tpl];mname=LOOT_MESH[d.tpl]||'generic';const s=Assets.size('loot',mname);o.r=Math.max(0.08,s.r);o.h=Math.max(0.08,s.h);o.mass=t.w*0.55;o.sz=t.sz;o.frag=t.frag||0;o.name=t.n;o.ic=t.ic;o.curse=t.curse;o.rar=t.r;}
  const m=Assets.clone(lib,mname);o.mesh=new THREE.Group();o.mesh.add(m);if(d.special==='survivor'){const rg=Assets.rig('player');if(rg){o.mesh.remove(m);applyCosmetics(rg.root,{hair:2,face:2,outfit:0,helmet:0,pack:0,acc:0,color:4});rg.play('dead',0);rg.mixer.update(0.1);o.mesh.add(rg.root);}}if(d.special==='flare'){o.fxL=xLight(0xff4020,2,9,2,null);o.fxL.position.copy(o.p);m.traverse(x=>{if(x.isMesh)x.material=new THREE.MeshBasicMaterial({color:0xff3010});});}
  if(d.kind==='item'&&ITEMS[d.tpl]&&(ITEMS[d.tpl].glow||ITEMS[d.tpl].pulse)){const c=ITEMS[d.tpl].c;o.glowC=c;o.glowOn=true;o.glowPulse=!!ITEMS[d.tpl].pulse;}
  o.mesh.position.copy(o.p);o.mesh.rotation.y=o.yaw;G.scene.add(o.mesh);G.objs.push(o);G.objById[o.id]=o;return o;}
function removeObj(o){if(!o)return;if(o.fxL){G.vl=G.vl.filter(l=>l!==o.fxL);o.fxL=null;}G.scene.remove(o.mesh);G.objs=G.objs.filter(x=>x!==o);delete G.objById[o.id];}
function vanLocked(){const M=G.mission;return !!(M&&!M.sandbox&&!M.tutorial&&M.time<(M.vanLockT||0));}
function inVanZone(p){const z=G.vanZone;if(vanLocked())return false;return z&&p.x>z.x0&&p.x<z.x1&&p.z>z.z0&&p.z<z.z1&&p.y>z.y0-0.4&&p.y<z.y1;}
function objGround(o){/* floor incl. low props */let g=groundY(G.map,o.k,o.p.x,o.p.z);nearCols(G.map,o.k,o.p.x,o.p.z,_cols);for(const b of _cols){if(!b.prop)continue;if(o.p.x>b.x0-o.r*0.5&&o.p.x<b.x1+o.r*0.5&&o.p.z>b.z0-o.r*0.5&&o.p.z<b.z1+o.r*0.5){const top=layerY(o.k)+b.h;if(o.p.y>=top-0.35&&top>g)g=top;}}return g;}
const _tmpV=new THREE.Vector3();
function stepObj(o,dt){
  if(o.held!==null||o.holders.length||o.carrier)return;
  if(o.sleep)return;
  const grav=G.gravity;o.v.y-=grav*dt;
  o.p.x+=o.v.x*dt;o.p.z+=o.v.z*dt;o.p.y+=o.v.y*dt;
  /* layer by height */const g=objGround(o);
  if(o.p.y<=g){const imp=-o.v.y;o.p.y=g;
    if(imp>2.5){const vol=clamp(imp/9,0.15,1);o.v.y=imp*0.28;o.v.x*=0.6;o.v.z*=0.6;o.spin*=0.5;if(G.t-o.lastImpact>0.15){o.lastImpact=G.t;Aud.impact(vol*(o.noise||0.6),o.p,o.prop==='barrel'?'metal':null);emitNoise(o.p,o.k,vol*(o.noise||0.6),'impact');
      if(o.frag&&!o.broken){const recent=G.t-(o.thrownAt||0)<4;const th=(recent&&o.harsh?[99,5,4,3]:recent?[99,12,10,8]:[99,9.5,7.5,5.5])[o.frag]||99;if(imp>th)breakObj(o);}}}
    else{o.v.y=0;o.onGround=true;const f=Math.pow(0.05,dt);o.v.x*=f;o.v.z*=f;o.spin*=f;if(Math.abs(o.v.x)+Math.abs(o.v.z)<0.05){o.v.set(0,0,0);o.sleep=true;}}
  }else o.onGround=false;
  const p2={x:o.p.x,z:o.p.z};const hit=collideCircle(G.map,o.k,p2,o.r,o.p.y,o.h);
  if(hit){const sp=Math.hypot(o.v.x,o.v.z);if(sp>2.5&&G.t-o.lastImpact>0.15){o.lastImpact=G.t;Aud.impact(clamp(sp/9,0.15,0.8)*(o.noise||0.6),o.p,o.prop==='barrel'?'metal':null);emitNoise(o.p,o.k,clamp(sp/9,0.15,0.9)*(o.noise||0.6),'impact');if(o.frag&&!o.broken){const recent=G.t-(o.thrownAt||0)<4;if(sp>((recent&&o.harsh?[99,6,5,3.8]:recent?[99,13,11,9]:[99,10.5,8.5,6.5])[o.frag]||99))breakObj(o);}}
    /* reflect */const nx=p2.x-o.p.x,nz=p2.z-o.p.z;const nl=Math.hypot(nx,nz);if(nl>1e-5){const dot=(o.v.x*nx+o.v.z*nz)/nl;if(dot<0){o.v.x-=nx/nl*dot*1.4;o.v.z-=nz/nl*dot*1.4;}}o.p.x=p2.x;o.p.z=p2.z;}
  o.yaw+=o.spin*dt;
  /* layer tracking on ramps / falls */o.k=clamp(Math.round(-(o.p.y)/LAYER_GAP+0.35-0.35),0,G.map.L-1);if(o.p.y<layerY(G.map.L-1)-2){o.p.y=layerY(G.map.L-1);o.v.set(0,0,0);}
}
function stepObjPairs(){const a=G.objs;for(let i=0;i<a.length;i++){const o=a[i];if(o.sleep||o.held!==null)continue;for(let j=0;j<a.length;j++){if(i===j)continue;const q=a[j];if(q.k!==o.k||q.held!==null)continue;const dx=q.p.x-o.p.x,dz=q.p.z-o.p.z,rr=o.r+q.r;if(Math.abs(dx)>rr||Math.abs(dz)>rr)continue;if(Math.abs(q.p.y-o.p.y)>Math.max(o.h,q.h))continue;const d=Math.hypot(dx,dz);if(d<rr&&d>1e-4){const push=(rr-d)*0.5;const nx=dx/d,nz=dz/d;const mo=o.mass/(o.mass+q.mass);o.p.x-=nx*push*(1-mo);o.p.z-=nz*push*(1-mo);q.p.x+=nx*push*mo;q.p.z+=nz*push*mo;q.sleep=false;const sp=Math.hypot(o.v.x,o.v.z);if(sp>2){q.v.x+=nx*sp*0.4*(1-mo);q.v.z+=nz*sp*0.4*(1-mo);o.v.x*=0.6;o.v.z*=0.6;if(q.kind==='prop'||sp>4){Aud.impact(0.3,q.p);}}}}}}
function breakObj(o){if(o.value>0&&o.k===P.k&&!o.broken&&dist2(o.p.x,o.p.z,P.pos.x,P.pos.z)<9){floatText('BROKEN  -'+fmt(o.value)+' cr','red');G.fx.shake+=0.15;}if(o.broken)return;o.broken=true;const lost=o.value*0.85;o.value=Math.round(o.value*0.15);Aud.shatter(o.p);emitNoise(o.p,o.k,1.0,'break');o.mesh.traverse(m=>{if(m.isMesh){m.material=new THREE.MeshStandardMaterial({color:0x2a2a2a,roughness:1});}});o.mesh.scale.set(1,0.35,1);o.glowOn=false;
  const who=o.lastHolder!==undefined&&o.lastHolder!==null?nameOf(o.lastHolder):'someone';toast(''+(o.name||'Something')+' broke! -'+fmt(lost)+' cr ('+who+')');G.mission.stats.broken++;G.mission.brokenValue+=lost;if(o.lastHolder!==undefined&&o.lastHolder!==null)pstat(o.lastHolder,'broke',lost);if(lost>1500)ach('broke');if(mpHost())bcast({t:'ev',k:'break',id:o.id});}
function updateObjMeshes(dt){for(const o of G.objs){if(o.held!==null||o.holders.length){/* holder-driven */}
  else if(!mpHost()&&o.net&&MP.on){o.p.lerp(o.net.p,Math.min(1,dt*10));o.yaw=lerp(o.yaw,o.net.yaw,dt*10);if(o.net.k!==undefined)o.k=o.net.k;}
  o.mesh.position.copy(o.p);o.mesh.rotation.y=o.yaw;o.mesh.rotation.z=o.onGround||o.held!==null?0:Math.sin(G.t*6+o.p.x)*0.3;

  const inv=inVanZone(o.p)&&o.k===0;if(inv!==o.inVan){o.inVan=inv;if(inv&&o.kind==='item'&&o.value>0){Aud.ui('cash');toast(''+o.name+' loaded · '+fmt(o.value)+' cr');}updateVanHud();}
}}
function vanValue(){let v=0;for(const o of G.objs)if(o.inVan&&o.kind==='item')v+=o.value;return v;}
/* ================= LOCAL PLAYER ================= */
const P={id:0,pos:new THREE.Vector3(),vel:new THREE.Vector3(),yaw:0,pitch:0,k:0,eye:1.62,crouch:false,sprint:false,onGround:true,stamina:1,hp:100,downed:false,dead:false,bleed:0,noise:0,noiseT:0,flash:true,batt:1,radio:{on:false,ch:1,batt:1},pockets:[],hands:null,carryW:0,stepT:0,bob:0,lastNoise:0,hurtT:0,medkits:0,flares:0,spare:0,talk:false,micLvl:0,darkT:0,inVan:false,mia:false,spectate:null,revT:0,useT:0,useTarget:null,blind:0,slow:0,lookW:false,alone:0,distance:0,lastPos:null,scream:0,curseT:{},adren:1};
const K={};let mouseDX=0,mouseDY=0,throwCharge=0,throwing=false;
function playerReset(){P.pos.set(G.map.spawn.x,0,G.map.spawn.z);P.k=0;P.vel.set(0,0,0);P.yaw=Math.PI;P.pitch=0;P.hp=100;P.downed=false;P.dead=false;P.bleed=0;P.stamina=1;P.batt=1;P.radio={on:false,ch:1,batt:1};P.pockets=[];P.hands=null;P.flash=true;P.mia=false;P.spectate=null;P.medkits=S.up.medkit;P.flares=[0,2,4,6][S.up.flares]+(perk(5)?2:0);P.spare=S.up.batt;P.blind=0;P.slow=0;P.alone=0;P.hidden=false;P.hideSpot=null;P.killCam=null;P.breath=0;P.gaspT=0;$('hideUI').style.display='none';$('hideVig').style.display='none';P.minHp=101;P.minHpSrc=null;P.fallThru=null;P.fellFloor=false;P.vanMed=false;P.vanChgT=0;P.survNext=0;G.vanRadT=0;G.opCall=null;P.deathSrc=null;P.lastHurtSrc=null;P.distance=0;P.lastPos=null;P.scream=0;P.curseT={};P.adren=1;P.darkT=0;P.eye=1.62;
  if(G.mission.weekly==='noflash')P.flash=false;}
function pocketCap(){return ([2,3,4,5][S.up.pack-1]||2)+(perk(4)?1:0);}
function pocketCost(o){return o.sz>=1?2:1;}
function pocketUsed(){let n=0;for(const id of P.pockets){const o=G.objById[id];n+=o?pocketCost(o):1;}return n;}
function canPocket(o){return !!o&&o.sz<=1&&o.kind!=='prop'&&pocketUsed()+pocketCost(o)<=pocketCap();}
function netPocket(o){if(mpHost())bcast({t:'ev',k:'held',id:o.id,pid:P.id,pocket:true});else sendAct({k:'grab',id:o.id,pocket:true});}
function pocketHeld(){if(!P.hands)return false;const o=G.objById[P.hands];if(!canPocket(o)){if(o&&o.sz>=2)toast('Too big for a pocket.');else toast('Pockets full ('+pocketUsed()+'/'+pocketCap()+').');return false;}P.pockets.push(o.id);o.held=P.id;o.mesh.visible=false;P.hands=null;P.grabAnim=0.7;updateInv();invPop(P.pockets.length-1);Aud.ui('click');toast('Pocketed '+(o.name||'item'));netPocket(o);return true;}
function carryWeight(){let w=0;for(const id of P.pockets){const o=G.objById[id];if(o)w+=o.mass;}if(P.hands){const o=G.objById[P.hands];if(o)w+=o.mass;}return w;}
function moveSpeed(){let s=P.crouch?2.1:(P.sprint&&P.stamina>0.02?6.4:4.1);const w=carryWeight();s*=clamp(1-w/140,0.65,1);if(P.hands){const o=G.objById[P.hands];if(o&&o.sz>=2)s*=0.9;if(o&&o.sz>=3)s*=0.72;}if(S.up.armor>=3)s*=0.92;if(P.downed)s=1.1;if(P.slow>0)s*=0.5;if(G.mission.weekly==='heavy')s*=0.85;return s;}
function updatePlayer(dt){
  if(P.dead){updateSpectate(dt);return;}
  const cam=G.cam;
  /* look */const smo=Math.min(0.85,Math.max(0,S.set.smooth||0));P.smDX=(P.smDX||0)*smo+mouseDX*(1-smo);P.smDY=(P.smDY||0)*smo+mouseDY*(1-smo);if(Math.abs(P.smDX)<0.01)P.smDX=0;if(Math.abs(P.smDY)<0.01)P.smDY=0;mouseDX=P.smDX;mouseDY=P.smDY;const mdx=mouseDX,mdy=mouseDY;const sens=S.set.sens*0.0022;P.yaw-=mouseDX*sens;P.pitch-=mouseDY*sens*(S.set.invertY?-1:1);P.pitch=clamp(P.pitch,S.set.tp?-1.15:-1.5,S.set.tp?1.25:1.5);if(P.hidden){let hy=((P.yaw-P.hideYaw+Math.PI*3)%(Math.PI*2))-Math.PI;hy=clamp(hy,-0.5,0.5);P.yaw=P.hideYaw+hy;P.pitch=clamp(P.pitch,-0.45,0.45);}hideTick(dt);hazardTick(dt);mouseDX=mouseDY=0;P.swayX=lerp(P.swayX||0,clamp(-mdx*0.0012,-0.04,0.04),1-Math.exp(-7*dt));P.swayY=lerp(P.swayY||0,clamp(mdy*0.0009,-0.03,0.03),1-Math.exp(-7*dt));
  /* move input */let ix=0,iz=0;if(held('forward')||K.ArrowUp)iz-=1;if(held('back')||K.ArrowDown)iz+=1;if(held('left')||K.ArrowLeft)ix-=1;if(held('right')||K.ArrowRight)ix+=1;if(GP.mx||GP.my){ix+=GP.mx;iz+=GP.my;}if(TOUCH.mx||TOUCH.my){ix+=TOUCH.mx;iz+=TOUCH.my;}if(P.hidden){ix=0;iz=0;P.vel.x=0;P.vel.z=0;if(P.hideSpot){P.pos.x=P.hideSpot.x;P.pos.z=P.hideSpot.z;}}
  const il=Math.hypot(ix,iz);if(il>1){ix/=il;iz/=il;}
  {const sIn=!!(held('sprint')||K.ShiftRight||GP.sprint);if(S.set.sprintToggle){if(sIn&&!P._sHeld)P.sprintT=!P.sprintT;P._sHeld=sIn;if(iz>=0||P.stamina<=0.02)P.sprintT=false;P.sprint=!!P.sprintT&&iz<0&&!P.downed;}else P.sprint=sIn&&iz<0&&!P.downed;}
  const wantCrouch=!!(held('crouch')||K.ControlLeft||GP.crouch);if(S.set.crouchToggle){if(wantCrouch&&!P._cHeld)P.crouch=!P.crouch;P._cHeld=wantCrouch;}else P.crouch=wantCrouch;
  if(P.downed)P.crouch=true;
  const sp=moveSpeed();const sy=Math.sin(P.yaw),cy=Math.cos(P.yaw);
  const wx=(ix*cy+iz*sy)*sp,wz=(-ix*sy+iz*cy)*sp; /* yaw 0 = looking -z */
  const acc=P.onGround?12:3;P.vel.x=lerp(P.vel.x,wx,1-Math.exp(-acc*dt));P.vel.z=lerp(P.vel.z,wz,1-Math.exp(-acc*dt));
  if(P.sprint&&il>0){P.stamina=Math.max(0,P.stamina-dt*0.16*(G.map.loc.cold?1.3:1)/(perk(1)?1.15:1));if(P.stamina<=0)P.sprint=false;}else P.stamina=Math.min(1,P.stamina+dt*(P.crouch?0.18:0.12)*(G.map.loc.cold?0.6:1)*(perk(1)?1.15:1)*(P.inSafe?1.8:1));if(P.inSafe&&P.hp<60&&!P.dead&&!P.downed){P.hp=Math.min(60,P.hp+dt*1.2);}
  if(P.grabbedT&&G.t<P.grabbedT){P.vel.x=0;P.vel.z=0;}
  /* jump: buffered press + coyote time */{const jp=!P.hidden&&!!(held('jump')||GP.jump);if(jp&&!P._jHeld)P.jumpBuf=0.12;else P.jumpBuf=Math.max(0,(P.jumpBuf||0)-dt);P.coyote=P.onGround?0.1:Math.max(0,(P.coyote||0)-dt);if(P.jumpBuf>0&&P.coyote>0&&!P.downed&&P.stamina>0.05){P.vel.y=Math.sqrt(2*G.gravity*(G.gravity<12?1.6:1.1));P.onGround=false;P.coyote=0;P.jumpBuf=0;P.stamina-=0.06;}P._jHeld=jp;}
  P.vel.y-=G.gravity*dt;
  P.pos.x+=P.vel.x*dt;P.pos.z+=P.vel.z*dt;P.pos.y+=P.vel.y*dt;
  /* ground */let g=groundY(G.map,P.k,P.pos.x,P.pos.z);nearCols(G.map,P.k,P.pos.x,P.pos.z,_cols);for(const b of _cols){if(!b.prop)continue;if(P.pos.x>b.x0-0.1&&P.pos.x<b.x1+0.1&&P.pos.z>b.z0-0.1&&P.pos.z<b.z1+0.1){const top=layerY(P.k)+b.h;if(P.pos.y>=top-0.6&&top>g&&(b.h<=0.6||b.step||P.pos.y>=top-0.2))g=top;}}
  if(P.pos.y<=g){if(P.fellFloor){P.fellFloor=false;if(P.vel.y<-9){hurt(9,'fall');Aud.impact(0.8,P.pos);P.landT=0.3;G.fx.shake+=0.5;P.vel.y=0;}}if(P.vel.y<-9){hurt(Math.min(40,(-P.vel.y-9)*5),'fall');}else if(P.vel.y<-4){Aud.drop(0.3,null);P.landT=0.3;G.fx.shake+=0.18;}P.pos.y=g;P.vel.y=0;P.onGround=true;}else P.onGround=false;
  /* walls */const p2={x:P.pos.x,z:P.pos.z};collideCircle(G.map,P.k,p2,0.36,P.pos.y,1.7);P.pos.x=p2.x;P.pos.z=p2.z;
  /* creature bodies */for(const c of G.creatures){if(!c.visible||c.k!==P.k||c.kind==='hanger'||c.kind==='drifter'||c.kind==='window'||(c.kind==='crawler'&&c.ceiling))continue;const rr=CR_CFG[c.kind].r+0.36;const dx=P.pos.x-c.pos.x,dz=P.pos.z-c.pos.z;const d=Math.hypot(dx,dz);if(d<rr&&d>1e-4){P.pos.x=c.pos.x+dx/d*rr;P.pos.z=c.pos.z+dz/d*rr;}}
  /* ceiling */const ceil=layerY(P.k)+WALL_H-0.1;if(P.fallThru!=null&&(P.onGround||P.pos.y+P.eye<ceil-0.05))P.fallThru=null;if(P.fallThru==null&&!stairAtPos(G.map,P.k,P.pos.x,P.pos.z)&&cellAt(G.map,P.k,P.pos.x,P.pos.z)!==T_YARD&&P.pos.y+P.eye>ceil){P.pos.y=ceil-P.eye;if(P.vel.y>0)P.vel.y=0;}
  /* layer */const st=stairAtPos(G.map,P.k,P.pos.x,P.pos.z);if(P.fallThru!=null){/* still dropping through the slab */}else if(st){const kk=P.pos.y<layerY(st.k)-LAYER_GAP*0.5?st.k+1:st.k;if(kk!==P.k){P.k=kk;onLayerChange();}}else{const kk=clamp(Math.round(-P.pos.y/LAYER_GAP),0,G.map.L-1);if(kk!==P.k&&Math.abs(P.pos.y-layerY(kk))<1.5){P.k=kk;onLayerChange();}}
  /* eye height */const te=P.downed?0.55:(P.crouch?0.95:1.62);P.eye=lerp(P.eye,te,1-Math.exp(-10*dt));
  /* head bob & steps */const hs=Math.hypot(P.vel.x,P.vel.z);if(hs>0.5&&P.onGround){P.bob+=dt*hs*1.6;P.stepT+=dt*hs;const stepLen=P.crouch?1.4:(P.sprint?2.4:1.9);if(P.stepT>stepLen){P.stepT=0;const vol=P.crouch?0.1:(P.sprint?0.5:0.28);const boots=[1,0.6,0.35][S.up.boots-1]||1;Aud.step(vol*0.6,null,P.crouch,surfaceAt(P.k,P.pos.x,P.pos.z));emitNoise(P.pos,P.k,vol*boots*(perk(3)?0.8:1),'step');}}else P.bob=lerp(P.bob,0,dt*5);
  const bobY=Math.sin(P.bob*2)*(P.sprint?0.05:0.025)*(hs>0.5?1:0),bobX=Math.cos(P.bob)*0.02*(hs>0.5?1:0);
  cam.position.set(P.pos.x+bobX*cy,P.pos.y+P.eye+bobY,P.pos.z-bobX*sy);
  cam.rotation.order='YXZ';cam.rotation.set(P.pitch,P.yaw,Math.sin(P.bob)*0.006*(hs>0.5?1:0)+(G.fx.shake>0?Math.sin((G.fx.shT||0)*1.1)*Math.min(1,G.fx.shake)*Math.min(1,G.fx.shake)*0.04*S.set.shake:0));
  /* out of bounds rescue */{const m=G.map;if(m&&!P.dead){const top=layerY(0)+WALL_H+0.6,bot=layerY(m.L-1)-3;if(P.pos.y>top||P.pos.y<bot){if(P.pos.y>top){P.k=0;}P.pos.y=layerY(P.k);P.vel.set(0,0,0);unstick();sysMsg('You left the map — putting you back on the floor.','warn',5);}}}
  /* stuck watchdog */if(!P.stuckRef)P.stuckRef=P.pos.clone();if(il>0&&P.onGround&&!P.dead&&!P.downed&&!(P.grabbedT>G.t)&&!P.inVan){if(P.pos.distanceTo(P.stuckRef)>0.35){P.stuckT=0;P.stuckRef.copy(P.pos);}else{P.stuckT=(P.stuckT||0)+dt;if(P.stuckT>2.2&&!(P.stuckMsgT>G.t-8)){P.stuckMsgT=G.t;sysMsg('You are pushing against something and not moving. Press J (or tap UNSTICK) to hop to the nearest open floor.','warn',7,{label:'UNSTICK',fn:unstick});}}}else{P.stuckT=0;P.stuckRef.copy(P.pos);}
  /* camera juice */if(P.landT>0){P.landT-=dt;cam.position.y-=Math.sin(P.landT/0.3*Math.PI)*0.09;}if(P.kick>0){P.kick-=dt*2.5;cam.rotation.z+=Math.sin(P.kick*9)*0.02*P.kick*S.set.shake;cam.rotation.x-=P.kick*0.02*S.set.shake;}
  const wantFov=S.set.fov+((P.sprint&&il>0&&P.stamina>0.02)?7:0)+(P.grabbedT&&G.t<P.grabbedT?-6:0)+(G.fx.danger||0)*7;if(Math.abs(cam.fov-wantFov)>0.05){cam.fov=lerp(cam.fov,wantFov,1-Math.exp(-6*dt));cam.updateProjectionMatrix();}
  if(G.vm){G.vm.visible=!P.dead;const carry=P.hands&&G.objById[P.hands];P.carryF=lerp(P.carryF||0,carry?1:0,1-Math.exp(-9*dt));P.grabAnim=(P.grabAnim||0)*Math.exp(-5*dt);const dip=Math.sin(Math.min(1,P.grabAnim)*Math.PI)*0.05;const vmx=clamp(0.17*cam.aspect,0.13,0.3);G.vm.position.set(vmx+(P.swayX||0)+P.carryF*0.12,-0.24+bobY*1.6+(P.swayY||0)-(P.crouch?0.03:0)-P.carryF*0.06-dip,-0.42);G.vm.rotation.set(0.06+(P.swayY||0)*1.5,-0.18-(P.swayX||0)*2,0.12-(P.swayX||0)*2);/* v190: click dip, sprint carry, breathing */if(P.flash!==G.vmFl){if(G.vmFl!==undefined)P.vmClick=1;G.vmFl=P.flash;}P.vmClick=(P.vmClick||0)*Math.exp(-10*dt);P.vmSpr=lerp(P.vmSpr||0,(P.sprint&&il>0&&P.stamina>0.02)?1:0,1-Math.exp(-7*dt));{const ck=P.vmClick,sp=P.vmSpr,br=Math.sin(G.t*1.6);G.vm.position.y-=0.014*ck+0.035*sp-0.0025*br;G.vm.position.x-=0.02*sp;G.vm.rotation.x-=0.11*ck+0.14*sp;G.vm.rotation.z+=0.16*sp+0.006*br;}if(G.vmLens)G.vmLens.color.setHex(P.flash&&P.batt>0?0xfff2c8:0x332b20);}
  /* third person: over-the-shoulder spring arm */if(S.set.tp&&!P.dead){const fx=-Math.sin(P.yaw)*Math.cos(P.pitch),fy=Math.sin(P.pitch),fz=-Math.cos(P.yaw)*Math.cos(P.pitch);const rx=Math.cos(P.yaw),rz=-Math.sin(P.yaw);
    /* shoulder: prefer right; swap to left when the right side has no room */const hx=P.pos.x,hz=P.pos.z;const roomR=losClear(G.map,P.k,hx,hz,hx+rx*0.7,hz+rz*0.7),roomL=losClear(G.map,P.k,hx,hz,hx-rx*0.7,hz-rz*0.7);const wantSide=(roomR||!roomL)?1:-1;P.tpSide=P.camSnap?wantSide:lerp(P.tpSide===undefined?1:P.tpSide,wantSide,1-Math.exp(-5*dt));
    /* look-ahead: lead the camera a little into the direction you move */const lvx=P.vel.x,lvz=P.vel.z;const lsp=Math.hypot(lvx,lvz);const lead=lsp>0.5?Math.min(0.35,lsp*0.06):0;const lx=lsp>0.5?lvx/lsp*lead:0,lz=lsp>0.5?lvz/lsp*lead:0;P.tpLx=P.camSnap?lx:lerp(P.tpLx||0,lx,1-Math.exp(-3*dt));P.tpLz=P.camSnap?lz:lerp(P.tpLz||0,lz,1-Math.exp(-3*dt));
    const px=P.pos.x+rx*0.45*P.tpSide+P.tpLx,py=P.pos.y+P.eye+0.15,pz=P.pos.z+rz*0.45*P.tpSide+P.tpLz;
    const want=camArm(P.k,px,pz,fx,fz,2.4);const cur=P.tpDist===undefined||P.camSnap?want:P.tpDist;P.tpDist=want<cur?lerp(cur,want,1-Math.exp(-16*dt)):lerp(cur,want,1-Math.exp(-3.5*dt));
    cam.position.set(px-fx*P.tpDist,py-fy*P.tpDist,pz-fz*P.tpDist);{const cp={x:cam.position.x,z:cam.position.z};collideCircle(G.map,P.k,cp,0.27,cam.position.y-0.3,0.6);cam.position.x=cp.x;cam.position.z=cp.z;}P.camSnap=false;}
  if(G.vm)G.vm.visible=G.vm.visible&&!S.set.tp;updateSelfAvatar(dt);
  /* death cam: pull back and watch it happen */if(P.killCam&&G.t<P.killCam.t&&P.downed&&!P.dead){const kc=P.killCam;const u=1-(kc.t-G.t)/2.6;const tgt=kc.c?kc.c.pos:P.pos;let dx=P.pos.x-tgt.x,dz=P.pos.z-tgt.z;let dl=Math.hypot(dx,dz);if(dl<0.2){dx=Math.sin(P.yaw);dz=Math.cos(P.yaw);dl=1;}const back=1.6+u*1.6;cam.position.set(P.pos.x+dx/dl*back,P.pos.y+0.8+u*1.7,P.pos.z+dz/dl*back);{const q={x:cam.position.x,z:cam.position.z};collideCircle(G.map,P.k,q,0.3,cam.position.y-0.3,0.6);cam.position.x=q.x;cam.position.z=q.z;}cam.lookAt(kc.c?tgt.x:P.pos.x,(kc.c?tgt.y+1.0:P.pos.y+0.4),kc.c?tgt.z:P.pos.z);if(G.vm)G.vm.visible=false;if(G.selfAv)G.selfAv.rig.root.visible=false;}
  if(G.fx.shake>0){const tr=Math.min(1,G.fx.shake);const sh=tr*tr*S.set.shake;G.fx.shT=(G.fx.shT||0)+dt*30;cam.position.y+=Math.sin(G.fx.shT*2.3)*sh*0.07;cam.position.x+=Math.sin(G.fx.shT*1.7)*sh*0.045;cam.position.z+=Math.sin(G.fx.shT*1.3)*sh*0.045;G.fx.shake=Math.max(0,G.fx.shake-dt*1.6);}
  /* distance stat */if(P.lastPos){P.distance+=P.lastPos.distanceTo(P.pos);P.lastPos.copy(P.pos);}else P.lastPos=P.pos.clone();
  /* flashlight */G.flash.intensity=0;if(P.flash&&P.batt>0&&!P.dead){const lv=S.up.flash;const base=[0,0.9,1.25,1.35,1.45,1.9][lv];G.flash.intensity=base*(P.batt<0.12?0.4+Math.random()*0.5:1)*(G.fx.flicker>0?(Math.random()<0.6?0.2:1):1);G.flash.angle=[0,0.4,0.42,0.42,0.6,0.55][lv];G.flash.distance=[0,18,24,26,26,34][lv];G.flash.color.setHex(lv>=5?0xf0f6ff:0xfff0d0);P.batt=Math.max(0,P.batt-dt/([0,240,300,480,480,420][lv])*(G.fx.drain?4:1));P.darkT=0;}else{P.darkT+=dt;if(P.darkT>180)ach('dark');}
  if(G.fx.flicker>0)G.fx.flicker-=dt;
  /* radio battery */if(P.radio.on&&!perk(2))P.radio.batt=Math.max(0,P.radio.batt-dt/600);
  /* bleed-out */if(P.downed){P.bleed-=dt;$('downedT').textContent=MP.on?'Bleeding out in '+Math.ceil(P.bleed)+'s · crawl, talk, wait for a revive':'Adrenaline in '+Math.ceil(P.bleed)+'s · crawl to safety';if(P.bleed<=0){if(MP.on&&Object.keys(MP.players).length>1)die();else{/* solo adrenaline once */if(P.adren>0){P.adren=0;P.downed=false;P.hp=40;$('downed').style.display='none';toast('Adrenaline. One time only.');Aud.sting('revive');}else die();}}}
  /* held item follow */updateHeld(dt);
  /* isolation */let near=false;for(const id in G.avatars){const a=G.avatars[id];if(a.k===P.k&&a.pos.distanceTo(P.pos)<12&&!a.dead)near=true;}if(!near&&MP.on&&Object.keys(MP.players).length>1)P.alone+=dt;
  /* in van */P.inVan=inVanZone(P.pos)&&P.k===0;Aud.setWet(P.k===0&&cellAt(G.map,0,P.pos.x,P.pos.z)===T_YARD?0.07:0.3);
  /* blind */if(P.blind>0){P.blind-=dt;$('vig').style.background='radial-gradient(ellipse at center,rgba(20,30,20,'+(0.9*Math.min(1,P.blind/2))+') 20%,rgba(0,0,0,.95) 100%)';if(P.blind<=0)$('vig').style.background='';}if(P.slow>0)P.slow-=dt;
  /* mic scream detect */if(P.micLvl>0.55&&G.t-P.scream>2){P.scream=G.t;G.mission.stats.screams++;pstat(P.id,'screams',1);}
  /* curses */updateCurses(dt);
}
function onLayerChange(){if(P.k===G.map.L-1&&G.map.L>=3)ach('deep');if(P.k===G.map.L-1)G.mission.reachedDeep=true;Aud.tone(60,0.6,'sine',0.15);}
function updateHeld(dt){if(!P.hands)return;const o=G.objById[P.hands];if(!o){P.hands=null;return;}
  const cam=G.cam;const fwd=new THREE.Vector3(0,0,-1).applyEuler(new THREE.Euler(P.pitch*0.6,P.yaw,0,'YXZ'));const dist=o.sz>=3?1.6:(o.sz>=2?1.1+o.r*0.6:0.75+o.r*0.4);const down=o.sz>=2?0.5:0.35;
  if(S.set.tp)_tmpV.set(P.pos.x,P.pos.y+P.eye,P.pos.z);else _tmpV.copy(cam.position);_tmpV.addScaledVector(fwd,dist);_tmpV.y-=down+ (o.sz>=2?0:0)+(P.crouch?0.1:0);
  if(o.sz>=3&&o.holders.length<2&&MP.on&&Object.keys(MP.players).length>1){/* dragging alone */o.p.lerp(_tmpV,Math.min(1,dt*1.2));}
  else if(o.holders.length>=2){/* two-player carry: midpoint of anchors handled by host snapshots; local anchor sent */o.anchor=_tmpV.clone();if(mpHost())twoCarryUpdate(o,dt);}
  else o.p.lerp(_tmpV,Math.min(1,dt*(o.sz>=2?9:16)));
  /* keep out of walls */const p2={x:o.p.x,z:o.p.z};collideCircle(G.map,P.k,p2,o.r*0.8,o.p.y,o.h);o.p.x=p2.x;o.p.z=p2.z;o.k=P.k;o.yaw=P.yaw;o.v.copy(P.vel);
  /* struggle: heavy items can slip when sprinting/jumping */if(o.sz>=2&&(!P.onGround||(P.sprint&&Math.random()<dt*0.08))){if(Math.random()<dt*0.3){dropHands(true);toast('You lost your grip!');}}
}
function twoCarryUpdate(o,dt){const anchors=[];if(o.holders.includes(P.id)&&o.anchor)anchors.push(o.anchor);for(const id of o.holders){if(id===P.id)continue;const a=G.avatars[id];if(a&&a.anchor)anchors.push(a.anchor);}if(anchors.length){const m=new THREE.Vector3();for(const a of anchors)m.add(a);m.divideScalar(anchors.length);o.p.lerp(m,Math.min(1,dt*6));}}
/* ---- interaction ---- */
const ray=new THREE.Raycaster();
function lookTarget(){/* returns {kind, obj/door/..., dist, label} nearest along view */const cam=G.cam;const fwd=new THREE.Vector3(0,0,-1).applyQuaternion(cam.quaternion);let best=null;
  const consider=(kind,ref,p,r,maxD,label)=>{const to=_tmpV.copy(p).sub(cam.position);const d=to.length();if(d>maxD)return;const along=to.dot(fwd);if(along<0)return;const perp=Math.sqrt(Math.max(0,d*d-along*along));const tol=r+0.12+0.1*d;if(perp<tol){const score=perp/tol+d*0.05;if(!best||score<best.score)best={kind,ref,dist:d,label,score};}};
  if(!P.downed&&!P.hidden)for(const p of G.props){if(p.n!=='locker'||p.k!==P.k)continue;consider('locker',p,new THREE.Vector3(p.x,layerY(P.k)+1.1,p.z),0.6,2.4,'Hide in locker');}
  if(!P.downed&&!P.hidden)for(const p of G.props){if(!p.vend||p.k!==P.k)continue;consider('vend',p,new THREE.Vector3(p.x,layerY(P.k)+1.1,p.z),0.7,2.6,vendLabel());}
  for(const o of G.objs){if(o.held!==null&&o.held!==P.id)continue;if(o.carrier)continue;if(o.k!==P.k&&Math.abs(o.p.y-P.pos.y)>2)continue;if(o.id===P.hands)continue;const lbl=o.kind==='prop'?'Grab '+o.prop:(o.value>0?'Pick up '+o.name+' · '+fmt(o.value)+' cr':'Pick up '+(o.name||'item'));consider('obj',o,new THREE.Vector3(o.p.x,o.p.y+o.h/2,o.p.z),o.r+0.15,o.sz>=2?3.2:2.6,lbl);}
  for(const id in G.doors){const d=G.doors[id];if(d.k!==P.k)continue;if(d.broken)continue;const lbl=d.blast?(d.open>0.5?'':(d.locked?'Blast door sealed — restore power':'Open blast door')):(d.locked?(hasKey()?'Unlock red door':'Locked (red)'):(d.open>0.5?'Close door':'Open door'));if(lbl)consider('door',d,new THREE.Vector3(d.x,layerY(d.k)+1.1,d.z),0.7,2.6,lbl);}
  for(const d of G.docs){if(d.k!==P.k||d.read)continue;consider('doc',d,new THREE.Vector3(d.x,layerY(d.k)+0.1,d.z),0.35,2.4,'Read document');}
  const m=G.map;if(m.gen&&m.gen.k===P.k&&!m.gen.on)consider('gen',m.gen,new THREE.Vector3(m.gen.x,layerY(m.gen.k)+0.8,m.gen.z),0.9,3,'Hold E · Restore power');
  {const sg=m.specials&&m.specials.sig;if(sg&&!sg.done){for(const g of sg.gens){if(g.on&&g.k===P.k)consider('siggen',g,new THREE.Vector3(g.x,layerY(g.k)+0.8,g.z),0.9,3,'Hold E · Shut down generator ('+sigFloor(g.k)+')');}if(sg.term&&sg.term.k===P.k)consider('sigterm',sg.term,new THREE.Vector3(sg.term.x,layerY(0)+0.8,sg.term.z),0.8,3,sg.term.read?'Terminal · order noted':'Hold E · Read the terminal');}}
  if(m.specials.terminal&&m.specials.terminal.k===P.k&&!m.specials.terminal.done){const t=m.specials.terminal;consider('term',t,new THREE.Vector3(t.x,layerY(t.k)+1,t.z),0.6,2.6,'Hold E · Download drive');}
  if(m.specials.beacon&&m.specials.beacon.k===P.k&&!m.specials.beacon.done){const t=m.specials.beacon;consider('beac',t,new THREE.Vector3(t.x,layerY(t.k)+1.2,t.z),0.7,2.8,'Hold E · Activate beacon');}
  {const br=m.specials&&m.specials.breakers;if(br)for(const b of br){if(b.done||b.k!==P.k)continue;consider('brk',b,new THREE.Vector3(b.x,layerY(b.k)+1.15,b.z),0.6,2.7,'Hold E · Throw the breaker');}}
  if(P.inVan&&G.mission.state==='play'){const v=m.van;consider('vradio',v,new THREE.Vector3(v.x-0.84,1.55,v.z+0.6),0.34,3.4,G.t<(G.vanRadT||0)?'Radio · dispatch is busy':'Radio · ask dispatch for a scan');if(!P.vanMed&&P.hp<100&&!P.downed)consider('vmed',v,new THREE.Vector3(v.x+0.95,1.62,v.z+0.64),0.3,3.4,'First-aid box · patch yourself up (one use)');if(P.batt<0.97&&!(G.t<(P.vanChgT||0)))consider('vchg',v,new THREE.Vector3(v.x+1.26,2.1,v.z+0.14),0.36,3.4,'Charger · swap your torch for a full one');}
  if(m.hatch&&P.k===0&&!G.mission.hatchUsed)consider('hatch',m.hatch,new THREE.Vector3(m.hatch.x,0.1,m.hatch.z),0.5,2.4,m.hatch.found?'Climb out (emergency hatch)':'Maintenance hatch');
  if(m.elev&&P.k!==undefined){const e=m.elev;const inCab=Math.abs(P.pos.x-e.wx)<1.1&&Math.abs(P.pos.z-e.wz)<1.1;if(inCab)consider('elev',e,new THREE.Vector3(e.wx-0.9,layerY(P.k)+1.3,e.wz+0.9),0.6,2.2,'Elevator · '+(P.k===0?'Descend to bottom':'Up to surface'));}
  if(G.mission.state==='play'&&P.k===0&&!P.inVan&&dist2(P.pos.x,P.pos.z,m.van.x,m.van.z-3.2)<9)consider('horn',null,new THREE.Vector3(m.van.x,1.3,m.van.z-3.4),0.9,2.6,(G.hornT>G.t)?'Horn recharging':'Sound the horn · every creature on this floor comes to the van');
  if(P.inVan&&G.mission.state==='play'&&!vanLocked())consider('van',null,new THREE.Vector3(m.van.x,1.5,m.van.z+0.3),0.9,2.6,mpHost()||!MP.on?'DEPART ('+readyCount()+' in van)':'Waiting for host to depart ('+readyCount()+' in van)');
  for(const id in G.avatars){const a=G.avatars[id];if(a.k!==P.k)continue;if(a.downed&&!a.dead)consider('revive',a,a.pos.clone().add(new THREE.Vector3(0,0.5,0)),0.8,2.4,'Hold E · Revive '+a.name);else if(P.medkits>0&&a.hp<100&&!a.dead)consider('heal',a,a.pos.clone().add(new THREE.Vector3(0,1,0)),0.6,2.2,'Hold H · Medkit '+a.name);}
  for(const c of G.creatures){if(c.kind==='mimic'&&c.state==='hidden'&&c.k===P.k)consider('mimic',c,c.pos.clone().add(new THREE.Vector3(0,0.35,0)),0.7,3,'Pick up Reinforced Strongbox · 6,500 cr');if(c.kind==='stack'&&c.state==='hidden'&&c.k===P.k)consider('stack',c,c.pos.clone().add(new THREE.Vector3(0,0.4,0)),0.7,3,'Pick up Sealed Container · 3,000 cr');}
  return best;}
function hasKey(){for(const id of P.pockets){const o=G.objById[id];if(o&&o.curse==='redkey')return true;}const h=P.hands&&G.objById[P.hands];return !!(h&&h.curse==='redkey');}
function interact(){if(P.dead)return;if(P.hidden){setHidden(false);return;}const t=lookTarget();if(!t)return;if(t.kind==='locker'){setHidden(true,t.ref);return;}if(t.kind==='vend'){useVend();return;}
  if(t.kind==='obj')grabObj(t.ref);
  else if(t.kind==='door')toggleDoor(t.ref);
  else if(t.kind==='doc')readDoc(t.ref);
  else if(t.kind==='hatch'){if(!t.ref.found){t.ref.found=true;toast('Emergency hatch found — leads to the yard');if(mpHost())bcast({t:'ev',k:'hatch'});else sendAct({k:'hatch'});}else{useHatch();}}
  else if(t.kind==='elev')useElevator();
  else if(t.kind==='van'){if(mpHost()||!MP.on)startDepart();}else if(t.kind==='horn')soundHorn();else if(t.kind==='vradio')vanRadio();else if(t.kind==='vmed')vanMed();else if(t.kind==='vchg')vanCharge();
  else if(t.kind==='stack'){if(mpHost())stackReveal(t.ref,P.id);else sendAct({k:'stack',id:t.ref.id});}
  else if(t.kind==='mimic'){if(mpHost())mimicTrigger(t.ref,P.id);else sendAct({k:'mimic',id:t.ref.id});}
}
function holdInteract(dt){/* E held: generator/terminal/beacon/revive */const t=lookTarget();if(!t||!(held('interact')||GP.use)){P.useT=0;P.useTarget=null;hidePrompt2();return;}
  if(['gen','term','beac','revive','siggen','sigterm','brk'].indexOf(t.kind)<0){P.useT=0;return;}
  if(P.useTarget!==t.ref){P.useT=0;P.useTarget=t.ref;}
  const need=t.kind==='brk'?4:t.kind==='gen'?6:t.kind==='term'?7:t.kind==='beac'?5:t.kind==='siggen'?6:t.kind==='sigterm'?3:4;P.useT+=dt;if(t.kind==='siggen'){emitNoise(P.pos,P.k,0.9,'machine');if(Math.random()<dt*6)Aud.tone(60+Math.random()*40,0.1,'sawtooth',0.08,null,{lp:300});}
  if(t.kind==='gen'){emitNoise(P.pos,P.k,0.9,'machine');if(Math.random()<dt*6)Aud.tone(80+Math.random()*60,0.1,'sawtooth',0.08,null,{lp:400});}
  if(t.kind==='term'&&Math.random()<dt*4)Aud.tone(1200+Math.random()*800,0.05,'square',0.04);
  $('prompt').textContent=t.label+' '+Math.round(P.useT/need*100)+'%';
  if(P.useT>=need){P.useT=0;if(t.kind==='gen')doPower();else if(t.kind==='term')doTerminal();else if(t.kind==='beac')doBeacon();else if(t.kind==='revive')doRevive(t.ref);else if(t.kind==='siggen')doSigGen(t.ref);else if(t.kind==='sigterm')doSigTerm();else if(t.kind==='brk')doBreaker(t.ref);}
}
function hidePrompt2(){}
function grabObj(o){if(P.downed&&o.sz>=1)return;
  if(o.sz===0&&canPocket(o)){P.pockets.push(o.id);o.held=P.id;o.lastHolder=P.id;o.mesh.visible=false;Aud.pickup();P.grabAnim=1;updateInv();invPop(P.pockets.length-1);if(mpHost())bcast({t:'ev',k:'held',id:o.id,pid:P.id,pocket:true});else sendAct({k:'grab',id:o.id,pocket:true});onPickup(o);if(o.value>0)floatText('+'+fmt(o.value)+' cr','gold');return;}
  if(o.sz>=3&&MP.on&&Object.keys(MP.players).length>1){/* two-player carry */if(P.hands)dropHands();o.holders.push(P.id);P.hands=o.id;o.lastHolder=P.id;o.sleep=false;if(mpHost())bcast({t:'ev',k:'holders',id:o.id,h:o.holders});else sendAct({k:'grab2',id:o.id});toast(o.holders.length<2?'Needs two people — call a friend':'Both carrying — move together');updateInv();onPickup(o);return;}
  if(P.hands){const h=G.objById[P.hands];if(h&&canPocket(h)){P.pockets.push(h.id);h.mesh.visible=false;P.hands=null;netPocket(h);toast('Pocketed '+(h.name||'item'));}else dropHands();}P.hands=o.id;o.held=P.id;o.lastHolder=P.id;o.sleep=false;o.mesh.visible=true;Aud.pickup();P.grabAnim=1;updateInv();if(mpHost())bcast({t:'ev',k:'held',id:o.id,pid:P.id});else sendAct({k:'grab',id:o.id});onPickup(o);if(o.value>0)floatText('+'+fmt(o.value)+' cr'+(o.frag?'  ·  fragile':''),o.frag?'red':'gold');
  if(o.sz>=2)toast('Heavy. No sprinting, no jumping. Doors are your enemy now.');}
function onPickup(o){G.mission.stats.pickups++;if(o.special==='camera')hintOnce('camera','The Polaroid. Left-click to shoot. The flash stuns whatever is in frame for a moment, and the company pays 500 cr for the first photo of each creature. Six shots.');if(o.curse)toast(''+o.name+': '+CURSE_DESC[o.curse]);if(o.curse==='phone'&&!P.curseT.phone)P.curseT.phone=20+Math.random()*40;if(o.curse==='photo'&&!P.curseT.photo)P.curseT.photo=180;if(o.curse==='redkey')G.mission.redkey=true;if(o.special==='tag'){objectiveProgress('researcher');}}
function dropHands(fumble){if(!P.hands)return;const o=G.objById[P.hands];P.hands=null;if(!o)return;o.held=null;o.holders=o.holders.filter(h=>h!==P.id);o.sleep=false;o.v.copy(P.vel);o.harsh=false;o.thrownAt=0;if(fumble){o.v.x+=(Math.random()-0.5)*3;o.v.z+=(Math.random()-0.5)*3;}else if(Math.hypot(P.vel.x,P.vel.z)<4.5){/* set it down gently instead of letting it fall */const gy=groundY(G.map,o.k,o.p.x,o.p.z);o.p.y=Math.max(o.p.y-1.2,gy+o.h*0.5+0.02);o.v.set(P.vel.x*0.4,-0.5,P.vel.z*0.4);if(o.frag)hintOnce('gentle','Dropping sets loot down gently. Hard throws (hold left-click and let fly) are what break fragile things.');}o.mesh.visible=true;Aud.drop(fumble?0.3:0.12,o.p);G.mission.stats.drops++;pstat(P.id,'dropv',o.value);updateInv();if(mpHost())bcast({t:'ev',k:'held',id:o.id,pid:null,p:[o.p.x,o.p.y,o.p.z],v:[o.v.x,o.v.y,o.v.z]});else sendAct({k:'drop',id:o.id,p:[o.p.x,o.p.y,o.p.z],v:[o.v.x,o.v.y,o.v.z]});}
function throwHands(power){if(!P.hands)return;const o=G.objById[P.hands];if(!o)return;if(o.special==='camera'){takePhoto(o);return;}if(o.holders.length>=2){dropHands();return;}P.hands=null;o.held=null;o.holders=[];o.sleep=false;const fwd=new THREE.Vector3(0,0,-1).applyQuaternion(G.cam.quaternion);const f=(4+power*10)*clamp(6/o.mass,0.25,1.6);o.harsh=power>=0.45;o.thrownAt=G.t;o.v.copy(fwd).multiplyScalar(f).add(P.vel);o.v.y+=1.5*power;o.spin=(Math.random()-0.5)*8;o.mesh.visible=true;Aud.noise(0.15,0.2,null,{f:1200,type:'highpass'});emitNoise(P.pos,P.k,0.3,'throw');G.mission.stats.thrown++;S.stats.thrown++;pstat(P.id,'thrown',1);if(S.stats.thrown>=50)ach('thrown');updateInv();if(mpHost())bcast({t:'ev',k:'held',id:o.id,pid:null,p:[o.p.x,o.p.y,o.p.z],v:[o.v.x,o.v.y,o.v.z],spin:o.spin});else sendAct({k:'drop',id:o.id,p:[o.p.x,o.p.y,o.p.z],v:[o.v.x,o.v.y,o.v.z],spin:o.spin});}
function takePocket(i){if(P.downed)return;const id=P.pockets[i];if(!id){if(P.hands)pocketHeld();return;}const o=G.objById[id];if(!o)return;P.pockets.splice(i,1);if(P.hands){const h=G.objById[P.hands];if(h&&canPocket(h)){P.pockets.push(h.id);h.mesh.visible=false;netPocket(h);}else dropHands();}P.hands=o.id;o.mesh.visible=true;updateInv();Aud.ui('click');if(mpHost())bcast({t:'ev',k:'held',id:o.id,pid:P.id});else sendAct({k:'grab',id:o.id});}
function stashHands(){pocketHeld();}
function dropAll(){for(const id of P.pockets.slice()){const o=G.objById[id];if(o){o.held=null;o.mesh.visible=true;o.p.copy(P.pos);o.p.y+=0.5;o.v.set((Math.random()-0.5)*2,1,(Math.random()-0.5)*2);o.sleep=false;o.k=P.k;if(mpHost())bcast({t:'ev',k:'held',id:o.id,pid:null,p:[o.p.x,o.p.y,o.p.z],v:[o.v.x,o.v.y,o.v.z]});else sendAct({k:'drop',id:o.id,p:[o.p.x,o.p.y,o.p.z],v:[o.v.x,o.v.y,o.v.z]});}}P.pockets=[];dropHands();updateInv();}
function toggleDoor(d){if(d.blast){if(d.open>0.5)return;if(d.locked){toast('Sealed. Restore power or find another way.');Aud.ui('bad');return;}setDoor(d,1);return;}
  if(d.jam){toast('Jammed.');Aud.ui('bad');return;}
  if(d.locked){if(hasKey()){d.locked=false;toast('The red key turns. Something far away notices.');if(mpHost())G.director.aggro+=0.5;setDoor(d,1);if(mpHost())bcast({t:'ev',k:'unlock',id:d.id});else sendAct({k:'unlock',id:d.id});}else{toast('Locked. It wants a red key.');Aud.ui('bad');}return;}
  const heavy=P.hands&&G.objById[P.hands]&&G.objById[P.hands].sz>=2;if(heavy&&Math.random()<0.15){toast('Can\'t get the door with this thing…');Aud.ui('bad');emitNoise(P.pos,P.k,0.4,'door');return;}
  setDoor(d,d.target>0.5?0:1);G.mission.stats.doors++;S.stats.doors++;pstat(P.id,'doors',1);}
function setDoor(d,target,slam){d.target=target;if(target===0&&mpHost())noteDoorClosed(P.id,d);const p=new THREE.Vector3(d.x,layerY(d.k)+1,d.z);Aud.door(p,slam);if(slam)doorSlamFeel(d);emitNoise(p,d.k,slam?0.8:0.2,'door');if(mpHost())bcast({t:'ev',k:'door',id:d.id,o:target,slam:!!slam});else if(MP.on)sendAct({k:'door',id:d.id,o:target});}
function doorSlamFeel(d){if(!d||d.k!==P.k)return;const dd=dist2(P.pos.x,P.pos.z,d.x,d.z);if(dd<8)G.fx.shake+=0.4*(1-dd/8);}
function updateDoors(dt){for(const id in G.doors){const d=G.doors[id];const sp=d.blast?0.6:(d.slamming?9:2.6);d.open=lerp(d.open,d.target,1-Math.exp(-sp*dt));if(Math.abs(d.open-d.target)<0.01)d.open=d.target;
  if(d.blast){if(d.mesh)d.mesh.position.y=d.open*2.55;continue;}
  if(d.mesh)d.mesh.rotation.y=d.baseRot+d.open*Math.PI*0.52*(d.rot===1?-1:1);
  if(d.rattle>0){d.rattle-=dt;if(d.mesh&&d.open<0.2)d.mesh.rotation.y+=Math.sin(G.t*47)*0.022*(d.rot===1?-1:1);if(d.k===P.k&&dist2(P.pos.x,P.pos.z,d.x,d.z)<14&&G.state==='play')hintOnce('doorRattle','Something is working the handle on the other side. Closed doors slow creatures down. They do not stop them.');}
  if(G.mission.weekly==='doors'&&mpHost()&&Math.random()<dt*0.012&&!d.locked){setDoor(d,d.target>0.5?0:1,Math.random()<0.4);}
  /* door hits player */if(!d.blast&&d.target>d.open+0.3&&d.k===P.k){const dd=dist2(P.pos.x,P.pos.z,d.x,d.z);if(dd<0.9&&Math.random()<dt*2){P.vel.x+=(P.pos.x-d.x)*4;P.vel.z+=(P.pos.z-d.z)*4;}}
}}
/* ---- story v220: the case file is recovered in order, whichever document you pick up ---- */
function storyNext(){S.story=S.story||{};for(let i=0;i<STORY.length;i++)if(!S.story[STORY[i].id])return i;return -1;}
function storyCount(){S.story=S.story||{};let n=0;for(const c of STORY)if(S.story[c.id])n++;return n;}
function storyDoc(i){const c=STORY[i];return {t:c.t,b:c.b,file:i+1};}
function storyGrant(){const i=storyNext();if(i<0)return null;S.story[STORY[i].id]=true;S.lore[STORY[i].id]=true;if(storyNext()<0)setTimeout(()=>ach('casefile'),1500);return storyDoc(i);}
function openCase(i){if(S.story&&S.story[STORY[i].id])showDoc(storyDoc(i));}
function openNote(id){const L=LORE.find(l=>l.id===id);if(L&&S.lore[id])showDoc(L);}
function readDoc(d){d.read=true;if(d.mesh)d.mesh.visible=false;const M=G.mission;M.stats.docs++;M.docsRead=(M.docsRead||0)+1;let L=null;
  const zero=M.loc&&M.loc.zero;if(storyNext()>=0&&(zero||!M.storyGiven||((M.storyGiven||0)<3&&Math.random()<0.5))){L=storyGrant();M.storyGiven=(M.storyGiven||0)+1;}
  if(!L){const fresh=LORE.filter(l=>!S.lore[l.id]);L=fresh.length?pick(fresh,Math.random):(LORE.find(l=>l.id===d.lore)||LORE[0]);S.lore[L.id]=true;}
  S.stats.docs++;if(Object.keys(S.lore).length>=5)ach('lore5');save();showDoc(L);if(mpHost())bcast({t:'ev',k:'doc',id:d.id});else sendAct({k:'doc',id:d.id});}
/* a crewmate read a page: you were there, so your own file moves on too */
function storyShared(){const M=G.mission;if(!M||storyNext()<0||(M.storyGiven||0)>=3&&!(M.loc&&M.loc.zero))return;const L=storyGrant();if(!L)return;M.storyGiven=(M.storyGiven||0)+1;save();toast('◆ CASE FILE '+String(L.file).padStart(2,'0')+' recovered by your crew. Read it in the Archive.','big');}
function showDoc(L){const st=L.file?'CASE FILE '+String(L.file).padStart(2,'0')+' / '+STORY.length:'RECOVERED';$('docP').innerHTML='<div class="stamp">'+st+'</div><h4>'+L.t.replace(/</g,'&lt;')+'</h4>'+L.b.replace(/</g,'&lt;')+'<div style="margin-top:20px;font-size:11px;color:#777">— press any key to close —</div>';$('docScr').classList.add('on');$('docScr').onclick=()=>{$('docScr').classList.remove('on');if(G.paused==='doc'){G.paused=false;if(G.state==='play')requestLock();}};G.paused='doc';document.exitPointerLock();}
function useHatch(){G.mission.hatchUsed=false;fade(1,()=>{P.pos.set(G.map.van.x-6,0,G.map.van.z-1);P.k=0;P.vel.set(0,0,0);fade(0);toast('You climb out into the rain.');});}
function useElevator(){if(G.elevBusy)return;G.elevBusy=true;const e=G.map.elev;const down=P.k===0;fade(1,()=>{Aud.noise(2.5,0.3,null,{f:200,a:0.5});Aud.tone(50,2.5,'sine',0.2);setTimeout(()=>{let tk=down?G.map.L-1:0;
  const glitch=G.stage>=4&&Math.random()<0.4;if(glitch)tk=ri(Math.random,1,G.map.L-1);P.pos.set(e.wx,layerY(tk),e.wz);P.k=tk;P.vel.set(0,0,0);Aud.tone(880,0.3,'sine',0.1);if(glitch){toast('That is not the floor you pressed.');if(mpHost())G.director.aggro+=0.3;}fade(0);G.elevBusy=false;emitNoise(P.pos,P.k,0.6,'elevator');onLayerChange();},2600);});}
function doPower(){const g=G.map.gen;g.on=true;Aud.play('generator',new THREE.Vector3(g.x,layerY(g.k)+1,g.z),1);toast('POWER RESTORED');Aud.ui('ok');Aud.alarm();if(G.map.exit.locked){G.map.exit.locked=false;setDoor(G.map.exit,1);}for(const l of G.lights)if(!l.eaten&&!l.dead){l.on=true;l.emerg=false;}objectiveProgress('power');if(mpHost())bcast({t:'ev',k:'power'});else sendAct({k:'power'});emitNoise(P.pos,P.k,1.0,'machine');if(mpHost())G.director.aggro+=0.6;}
function doTerminal(){const t=G.map.specials.terminal;t.done=true;spawnObj({kind:'item',tpl:17,value:1600,x:t.x,z:t.z-0.8,k:t.k,id:'drive_obj'});toast('Drive ejected — grab it');Aud.ui('ok');if(mpHost())bcast({t:'ev',k:'term'});else sendAct({k:'term'});}
function doBeacon(){const t=G.map.specials.beacon;t.done=true;toast('BEACON ACTIVE — the site knows you are here');Aud.alarm();objectiveProgress('beacon');emitNoise(P.pos,P.k,1.0,'beacon');if(mpHost()){G.director.aggro+=0.8;bcast({t:'ev',k:'beacon'});}else sendAct({k:'beacon'});}
function doRevive(a){if(mpHost())hostRevive(a.id);else sendAct({k:'revive',id:a.id});S.stats.revives++;ach('revive');}
function useMedkit(){if(P.medkits<=0||P.dead){return;}const t=lookTarget();if(t&&t.kind==='heal'){P.medkits--;if(mpHost())hostHeal(t.ref.id,50);else sendAct({k:'heal',id:t.ref.id});toast('Patched '+t.ref.name);updateInv();return;}if(P.hp>=100||P.downed)return;P.medkits--;P.hp=Math.min(100,P.hp+50);toast('Patched up');Aud.sting('revive');updateInv();}
function useFlare(){if(P.flares<=0||P.dead||G.mission.weekly==='noflash'&&false)return;P.flares--;const o=spawnObj({kind:'item',special:'flare',tpl:-1,x:P.pos.x,z:P.pos.z,y:P.pos.y+1.2,k:P.k,id:'fl'+Math.random().toString(36).slice(2,7)});o.name='Flare';o.flare=G.t+45;const fwd=new THREE.Vector3(0,0,-1).applyQuaternion(G.cam.quaternion);o.v.copy(fwd).multiplyScalar(7);o.v.y+=2;G.flareObjs.push(o);if(!Aud.play('flare',null,0.7))Aud.noise(0.4,0.4,null,{f:2500,type:'highpass'});emitNoise(P.pos,P.k,0.6,'flare');updateInv();if(mpHost())bcast({t:'ev',k:'flare',p:[o.p.x,o.p.y,o.p.z],v:[o.v.x,o.v.y,o.v.z],k:P.k,id:o.id});else sendAct({k:'flare',p:[o.p.x,o.p.y,o.p.z],v:[o.v.x,o.v.y,o.v.z],id:o.id});}
function swapBattery(){if(P.spare<=0)return;if(P.batt<0.5||P.radio.batt<0.5){P.spare--;if(P.batt<=P.radio.batt)P.batt=1;else P.radio.batt=1;toast('Battery swapped');Aud.ui('click');updateInv();}}
function hurt(amt,src){if(P.dead||P.downed&&src!=='bleed')return;const arm=[1,0.85,0.7,0.55][S.up.armor];amt*=arm;P.hp-=amt;P.lastHurtSrc=src;if(P.hp>0&&P.hp<(P.minHp===undefined?101:P.minHp)){P.minHp=P.hp;P.minHpSrc=src;}P.hurtT=1;P.kick=1;if(amt>=6&&src!=='gas'){try{spawnBlood(P.pos.x+(Math.random()-0.5)*0.5,P.pos.z+(Math.random()-0.5)*0.5,P.k,amt>=25?'splat':'drops',amt>=25?1.1:0.45+Math.random()*0.3);}catch(e){}}G.fx.shake+=Math.min(1.5,amt/30);if(amt>=12&&S.set.hitstop!==false)G.hitStop=Math.min(0.09,0.045+amt/500);Aud.sting('hit');G.mission.stats.damage+=amt;pstat(P.id,'dmg',amt);if(P.hp<=0){P.hp=0;goDown();}updateVitals();if(MP.on&&!mpHost())sendAct({k:'hp',hp:P.hp,dn:P.downed});}
function goDown(){if(P.downed)return;P.downed=true;P.deathSrc=P.lastHurtSrc||'unknown';if(P.hidden)setHidden(false);{let kc=null,kd=8;for(const c of G.creatures){if(c.k!==P.k||!c.visible)continue;const d=c.pos.distanceTo(P.pos);if(d<kd&&(c.kind===P.deathSrc||!kc)){kd=d;kc=c;}}P.killCam={t:G.t+2.6,c:kc};}P.bleed=MP.on&&Object.keys(MP.players).length>1?90:25;$('downed').style.display='block';Aud.sting('down');if(P.hands){const o=G.objById[P.hands];if(o&&o.sz>=1)dropHands(true);}toast(''+'You are down. Crawl. Yell.');G.mission.stats.downs++;pstat(P.id,'downs',1);if(mpHost())bcast({t:'ev',k:'down',pid:P.id});else sendAct({k:'down'});}
function die(){P.dead=true;P.downed=false;$('downed').style.display='none';dropAll();toast(''+'You died. Spectating.');Aud.sting('scare');G.mission.stats.deaths++;S.deaths++;pstat(P.id,'deaths',1);P.spectate=null;document.body.style.filter='grayscale(0.7)';if(mpHost())bcast({t:'ev',k:'dead',pid:P.id,p:[P.pos.x,P.pos.y,P.pos.z],k2:P.k});else sendAct({k:'dead',p:[P.pos.x,P.pos.y,P.pos.z],k2:P.k});spawnCorpse(P.id,P.pos,P.k);}
function spawnCorpse(pid,pos,k){const r=Assets.rig('player');applyCosmetics(r.root,MP.players[pid]?MP.players[pid].cos:S.cos);r.root.position.copy(pos);r.root.rotation.y=Math.random()*TAU;r.play('dead',0,true);r.mixer.update(1);G.scene.add(r.root);G.corpses=G.corpses||[];G.corpses.push({rig:r,pid});}
function updateSpectate(dt){const ids=Object.keys(G.avatars).filter(id=>!G.avatars[id].dead);if(ids.length){if(!P.spectate||ids.indexOf(P.spectate)<0)P.spectate=ids[0];const a=G.avatars[P.spectate];const bfx=-Math.sin(a.yaw),bfz=-Math.cos(a.yaw);const arm=camArm(a.k,a.pos.x,a.pos.z,bfx,bfz,3.2);const tgt=new THREE.Vector3(a.pos.x-bfx*arm,a.pos.y+1.6+arm*0.25,a.pos.z-bfz*arm);if(P.k!==a.k||!P.specLook){G.cam.position.copy(tgt);P.specLook=new THREE.Vector3(a.pos.x,a.pos.y+1.2,a.pos.z);}else G.cam.position.lerp(tgt,1-Math.exp(-6*dt));P.specLook.lerp(new THREE.Vector3(a.pos.x,a.pos.y+1.2,a.pos.z),1-Math.exp(-10*dt));G.cam.lookAt(P.specLook);P.pos.copy(a.pos);P.k=a.k;}else{/* free fly */const sens=S.set.sens*0.0022;P.yaw-=mouseDX*sens;P.pitch-=mouseDY*sens;mouseDX=mouseDY=0;const fwd=new THREE.Vector3(0,0,-1).applyEuler(new THREE.Euler(P.pitch,P.yaw,0,'YXZ'));let mv=0;if(K.KeyW)mv=1;if(K.KeyS)mv=-1;P.pos.addScaledVector(fwd,mv*8*dt);G.cam.position.copy(P.pos);G.cam.rotation.order='YXZ';G.cam.rotation.set(P.pitch,P.yaw,0);}G.flash.intensity=0;}
/* ---- noise system ---- */
const NOISES=[];
function takePhoto(o){if(o.shotCd>G.t)return;if((o.shots||0)<=0){toast('Out of film.');Aud.ui('bad');return;}o.shots--;o.shotCd=G.t+1.1;o.name='Polaroid ('+o.shots+')';updateInv();
  const fl=$('camFlash');if(fl&&S.set.flash!==false){fl.style.transition='none';fl.style.opacity='0.95';requestAnimationFrame(()=>{fl.style.transition='opacity .45s';fl.style.opacity='0';});}
  Aud.metalClick(null,0.2,2400);setTimeout(()=>Aud.noise(0.08,0.35,null,{f:6000,type:'highpass'}),40);G.fx.shake+=0.12;emitNoise(P.pos,P.k,0.45,'flash');if(G.flash)G.fx.flashBoost=0.35;
  {const ev=G.map.specials&&G.map.specials.evidence;if(ev){const pt=P.pitch||0,fx=-Math.sin(P.yaw)*Math.cos(pt),fy=Math.sin(pt),fz=-Math.cos(P.yaw)*Math.cos(pt);for(const e of ev){if(e.done||e.k!==P.k)continue;const dx=e.x-P.pos.x,dy=layerY(e.k)+0.2-(P.pos.y+1.5),dz=e.z-P.pos.z,dd=Math.hypot(dx,dy,dz);if(dd>8||dd<0.4||(fx*dx+fy*dy+fz*dz)/dd<0.7||!losClear(G.map,e.k,P.pos.x,P.pos.z,e.x,e.z))continue;evidenceDone(e.i);if(mpHost()){if(MP.on)bcast({t:'ev',k:'evid',i:e.i});}else sendAct({k:'evid',i:e.i});}}}
  const data={p:[P.pos.x,P.pos.y+1.5,P.pos.z],yaw:P.yaw,pitch:P.pitch||0,fl:P.k};if(mpHost())photoStun(P.id,data);else sendAct(Object.assign({k:'photo'},data));}
function photoStun(pid,a){const M=G.mission;if(!M)return;const px=a.p[0],py=a.p[1],pz=a.p[2];const fx=-Math.sin(a.yaw)*Math.cos(a.pitch),fy=Math.sin(a.pitch),fz=-Math.cos(a.yaw)*Math.cos(a.pitch);let hits=[];
  for(const c of G.creatures){if(c.k!==a.fl||!c.visible)continue;const dx=c.pos.x-px,dy=(c.pos.y+0.8)-py,dz=c.pos.z-pz;const d=Math.hypot(dx,dy,dz);if(d>12||d<0.3)continue;if((fx*dx+fy*dy+fz*dz)/d<0.8)continue;if(!losClear(G.map,c.k,px,pz,c.pos.x,c.pos.z))continue;hits.push(c);}
  for(const c of hits){if(c.kind==='hound'){c.state='cower';c.timer=2.4;c.cowerCd=6;c.fleeFrom=new THREE.Vector3(px,py,pz);}else if(c.kind!=='warden'&&c.kind!=='swarm'&&c.kind!=='drifter'&&c.kind!=='window'){c.stunT=Math.max(c.stunT||0,2.2);}
    M.photoed=M.photoed||{};if(!M.photoed[c.kind]){M.photoed[c.kind]=true;M.photoBonus=(M.photoBonus||0)+500;const cr=CREATURES[c.kind];hostEvent(pid,{k:'toast',s:'First photo of '+(cr?cr.n:c.kind)+' · +500 cr'});hostEvent(pid,{k:'photo',kind:c.kind});}}
  if(hits.length)hostEvent(pid,{k:'toast',s:''+hits.length+' in frame'});}
function vendTier(v){return v>=1500?['medkit','medkit']:v>=600?['battery','battery']:v>=250?['flare','flare']:null;}
function vendLabel(){const o=P.hands&&G.objById[P.hands];if(!o||o.kind!=='item')return 'Vending machine · hold something worth 250+ cr';if(o.special)return 'Vending machine · it does not want that';const t=vendTier(o.value||0);return t?'Feed it '+(o.name||'this')+' → '+t[1]:'Vending machine · '+(o.name||'this')+' is not worth enough (250+)';}
function useVend(){const o=P.hands&&G.objById[P.hands];if(!o||o.kind!=='item'||o.special){Aud.ui('bad');return;}const t=vendTier(o.value||0);if(!t){Aud.ui('bad');return;}P.hands=null;o.held=null;if(mpHost()){removeObj(o);if(MP.on)bcast({t:'ev',k:'rmobj',id:o.id});}else sendAct({k:'vend',id:o.id});
  if(t[0]==='medkit')P.medkits++;else if(t[0]==='battery')P.spare++;else P.flares++;updateInv();updateVitals&&updateVitals();Aud.ui('cash');Aud.metalClick(null,0.15,900);toast(''+t[1]+' dispensed. The company thanks you for your contribution.');G.mission.stats.vended=(G.mission.stats.vended||0)+1;}
function soundHorn(){if(G.hornT>G.t)return;G.hornT=G.t+25;const m=G.map;const p=new THREE.Vector3(m.van.x,1.3,m.van.z-3);Aud.tone(196,1.1,'sawtooth',0.55,p,{lp:900});Aud.tone(247,1.1,'sawtooth',0.4,p,{lp:900});Aud.tone(98,1.2,'square',0.25,p,{lp:400});G.fx.shake+=0.25;emitNoise(p,0,1.0,'horn');if(mpHost()){for(const c of G.creatures){if(c.k===0&&CR_CFG[c.kind]&&CR_CFG[c.kind].hear){c.lastHeard={x:p.x,z:p.z,k:0,t:G.t,loud:1,kind:'horn'};if(c.state==='chase'||c.state==='hunt'){c.state='investigate';c.target=null;}}}}else sendAct({k:'horn'});toast('HORN · everything on this floor is coming to the van. Move.','big');hintOnce('horn','The horn pulls every creature on the ground floor to the van and breaks their chase. Use it to free a teammate, then be somewhere else.');}
function setHidden(on,p){if(on===!!P.hidden)return;
  if(on){if(P.hands){const o=G.objById[P.hands];if(o&&o.sz>=2){toast('Too big to take in there. Drop it first.');Aud.ui('bad');return;}}
    if(mpHost())hostNoteHide(P.id,20,true);else sendAct({k:'hide'});
    P.hidden=true;P.hideSpot=p;P.hideYaw=p.rot;if(G.mission)G.mission.hid=true;P.pos.set(p.x,layerY(P.k),p.z);P.vel.set(0,0,0);P.breath=0;P.gaspT=0;P.flash=false;P.crouch=false;P.sprint=false;
    Aud.door(P.pos.clone().add(new THREE.Vector3(0,1,0)),false);$('hideUI').style.display='block';$('hideVig').style.display='block';G.fx.shake+=0.15;
    hintOnce('hide','You are inside. Hold Space to hold your breath when something is close: breathing is quiet, not silent, and gasping is loud. If it saw you climb in, it knows where you are.');}
  else{P.hidden=false;const sp=P.hideSpot;P.hideSpot=null;if(sp){const fx=Math.sin(P.hideYaw),fz=Math.cos(P.hideYaw);P.pos.set(sp.x+fx*0.95,layerY(P.k),sp.z+fz*0.95);const q={x:P.pos.x,z:P.pos.z};collideCircle(G.map,P.k,q,0.35,P.pos.y,1.6);P.pos.x=q.x;P.pos.z=q.z;Aud.door(P.pos.clone().add(new THREE.Vector3(0,1,0)),false);}
    $('hideUI').style.display='none';$('hideVig').style.display='none';}}
function hideTick(dt){if(!P.hidden)return;const hold=!!(held('jump')||GP.jump);
  if(hold&&P.gaspT<=0){P.breath=Math.min(1,P.breath+dt/7);if(P.breath>=1){P.gaspT=3;P.breath=0.35;emitNoise(P.pos,P.k,0.9,'gasp');if(!Aud.play('breath_close',null,0.9))Aud.noise(0.6,0.4,null,{f:900});toast('You gasped.');G.fx.shake+=0.35;if(mpHost())hostNoteHide(P.id,10,false);else sendAct({k:'gasp'});}}
  else{P.breath=Math.max(0,P.breath-dt/4);P.gaspT=Math.max(0,P.gaspT-dt);P.brT=(P.brT||0)-dt;if(P.brT<=0){P.brT=1.6;emitNoise(P.pos,P.k,0.2,'breath');}}
  const bar=$('breathBar');if(bar){bar.style.width=(P.breath*100)+'%';bar.style.background=P.breath>0.75?'var(--red)':'var(--teal)';}
  const tx=$('hideTxt');if(tx)tx.textContent=P.gaspT>0?'catching your breath…':(hold?'HOLDING BREATH':kn('interact')+' · get out    ·    hold '+kn('jump')+' · hold breath');}
function emitNoise(p,k,loud,kind){if(loud<=0)return;const n={x:p.x,y:p.y!==undefined?p.y:layerY(k),z:p.z,k,loud,kind,t:G.t,pid:P.id};NOISES.push(n);P.lastNoise=Math.max(P.lastNoise*0.5,loud);P.noise=Math.max(P.noise,loud);if(MP.on&&!mpHost()&&loud>=0.25)sendAct({k:'noise',p:[p.x,n.y,p.z],l:k,loud,kind});}
/* ---- curses ---- */
function updateCurses(dt){const held=[...P.pockets,P.hands].map(id=>id&&G.objById[id]).filter(Boolean);
  for(const o of held){if(!o.curse)continue;
    if(o.curse==='tape'&&Math.random()<dt*0.02){toast('The tape clicks on.');echoPlayClip(P.pos.clone(),false,0.5);}
    if(o.curse==='mask'&&Math.random()<dt*0.03){const p=P.pos.clone();p.x+=(Math.random()-0.5)*8;p.z+=(Math.random()-0.5)*8;Aud.creature('laugh',p,0.8);subtitle('[laughter, close]');}
    if(o.curse==='phone'){P.curseT.phone=(P.curseT.phone||30)-dt;if(P.curseT.phone<=0){P.curseT.phone=40+Math.random()*60;P.phoneRinging=G.t+12;Aud.creature('ring',P.pos,1);subtitle('[the black phone is ringing]');toast('It\'s ringing. Press F to answer. Or don\'t.');}}
    if(o.curse==='photo'){P.curseT.photo=(P.curseT.photo||180)-dt;if(P.curseT.photo<=0){P.curseT.photo=9999;toast('Something has developed in the empty photo. It is a picture of this room.');Aud.creature('window',P.pos,1);}}
    if(o.curse==='watcher'&&Math.random()<dt*0.01){toast('The camera is recording. There is a second figure in the footage.');G.fx.glitch=1;}
  }
  if(P.phoneRinging&&G.t>P.phoneRinging){P.phoneRinging=0;}
}
function answerPhone(){if(!P.phoneRinging)return;P.phoneRinging=0;ach('phone');Aud.radioClick();const r=Math.random();if(r<0.35){subtitle('"…don\'t use the elevator."');toast('A voice. It sounds like you.');echoPlayClip(P.pos.clone(),true,0.9);}else if(r<0.7){subtitle('[breathing]');toast('Breathing. Then a click.');if(mpHost())G.director.aggro+=0.5;else sendAct({k:'aggro',v:0.5});}else{subtitle('"Fourteen thousand. Bring the statue."');toast('A number and an instruction. Your loot value just doubled for 60 seconds.');G.mission.valueBoost=G.t+60;}}

const TOUCH={mx:0,my:0,on:false};
function unstick(){const m=G.map;if(!m||G.state!=='play')return;P.camSnap=true;const k=P.k;const cx0=Math.floor(P.pos.x/CELL),cz0=Math.floor(P.pos.z/CELL);
  for(let r=0;r<=5;r++){for(let dz=-r;dz<=r;dz++)for(let dx=-r;dx<=r;dx++){if(Math.max(Math.abs(dx),Math.abs(dz))!==r)continue;const cx=cx0+dx,cz=cz0+dz;if(cx<0||cz<0||cx>=m.W||cz>=m.H)continue;if(!walkable(m,k,cx,cz))continue;const lay=m.layers[k];if(lay.stairAt&&lay.stairAt[cz*m.W+cx])continue;
    P.pos.x=(cx+0.5)*CELL;P.pos.z=(cz+0.5)*CELL;P.pos.y=layerY(k);P.vel.set(0,0,0);P.stuckT=0;if(P.stuckRef)P.stuckRef.copy(P.pos);toast('Unstuck.');Aud.ui('click');return;}}
  toast('Could not find open floor nearby.');}

/* your own body, shown in third person (and never counted as another player) */
/* how far back a camera can sit along (-fx,-fz) from (px,pz) on floor k before a wall; 0.1 m march, 0.28 m margin */
function camArm(k,px,pz,fx,fz,maxD){let free=maxD;for(let d=0.15;d<=maxD;d+=0.1){const cx=px-fx*d,cz=pz-fz*d;if(!losClear(G.map,k,px,pz,cx,cz)){free=d-0.1;break;}}return Math.max(0.3,free-0.28);}
function updateSelfAvatar(dt){const want=S.set.tp&&G.state==='play'&&!P.dead&&!P.spectate&&(P.tpDist===undefined||P.tpDist>0.6);if(!G.selfAv){if(!want)return;const r=Assets.rig('player');if(!r)return;applyCosmetics(r.root,sanitizedCos());enhanceRig(r.root,'player');r.root.traverse(o=>{if(o.isMesh||o.isSkinnedMesh){o.castShadow=true;}});G.scene.add(r.root);G.selfAv={rig:r,anim:'idle',cosKey:JSON.stringify(sanitizedCos())};}
  const a=G.selfAv;a.rig.root.visible=want;if(!want)return;{const sc=sanitizedCos();const key=JSON.stringify(sc);if(a.cosKey!==key){applyCosmetics(a.rig.root,sc);a.cosKey=key;}}
  a.rig.root.position.copy(P.pos);a.rig.root.rotation.set(0,P.yaw+Math.PI,0);
  const spd=Math.hypot(P.vel.x,P.vel.z);const held=P.hands&&G.objById[P.hands];let an='idle';if(P.downed)an='crawl';else if(held&&held.sz>=1)an='carry';else if(P.crouch)an='crouch';else if(spd>5)an='run';else if(spd>0.4)an='walk';
  if(an!==a.anim){a.anim=an;a.rig.play(an,0.15,false);}a.rig.mixer.timeScale=(an==='crouch'&&spd<0.3)?0:(an==='walk'||an==='run'?clamp(spd/(an==='run'?6.4:4.1),0.5,1.6):1);a.rig.mixer.update(dt);}

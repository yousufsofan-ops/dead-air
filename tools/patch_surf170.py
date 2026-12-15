# surfaces v170: floors and ceilings get the wall treatment, and walls/floors/ceilings get real depth.
# - mkFloorTex: floor/ceiling texture = FLOOR_S x FLOOR_S metres, tiling both ways, mapped from world x/z
#   (old: one 512px canvas per 6 m cell). Kinds: tiles, wood, concrete, grate, stone; ceilings = board-formed concrete.
# - bakeSurf: shared pixel pass (was inline in mkWallTex). Roughness texture now carries height in R and puddles in B.
# - enhanceSurf: world-space UVs + parallax occlusion (off on low graphics) + puddles on wet sites. Replaces enhanceWall.
# Idempotent. Needs patch_walls160 applied first. Run from dead-air/:  python tools/patch_surf170.py && python build.py
import io, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def rd(n): return io.open(os.path.join(ROOT, 'src', n), encoding='utf-8').read()
def wr(n, s): io.open(os.path.join(ROOT, 'src', n), 'w', encoding='utf-8', newline='').write(s)
def cut(s, a, b, new, tag):
    """replace everything from anchor a up to (not including) anchor b"""
    if new in s: return s
    assert s.count(a) == 1 and s.count(b) >= 1, (tag, s.count(a), s.count(b))
    i = s.index(a); j = s.index(b, i)
    return s[:i] + new + s[j:]

SURF_JS = r'''/* ---- surfaces v170 ---- */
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
'''

s = rd('p4.js')
assert 'function mkWallTex(' in s, 'run patch_walls160 first'
# 1) wall generator: hand the pixel pass to bakeSurf, add per-kind relief depth
s = cut(s, "  /* per pixel: noise into colour and height", "/* wall U from world position",
        "  const out=bakeSurf(cc,hc,P,R,false);out.dep=({brick:0.03,stone:0.06,tiles:0.012,panel:0.02,plaster:0.014,stripes:0.014,concrete:0.018,rust:0.02,wood:0.022})[kind]||0.025;return out;}\n", 'wallbake')
# 2) enhanceWall -> shared surface code
s = cut(s, "/* wall U from world position", "function hex(c){", SURF_JS, 'surfjs')
# 3) materials
NEW_MATS = ("const ltex=map.loc.tex||{};disposeSurf(G.wallTex);disposeSurf(G.floorTex);disposeSurf(G.ceilTex);"
  "const wallTex=G.wallTex=mkWallTex(ltex.wall||'block',pal.wall,map.seed),floorTex=G.floorTex=mkFloorTex(ltex.floor||'tiles',pal.floor,map.seed),ceilTex=G.ceilTex=mkFloorTex('ceil',pal.ceil,map.seed,true),yardTex=mkTex('concrete','#1a1c1e');\n"
  "  const surfMat=(t,metal)=>new THREE.MeshStandardMaterial({map:t.map,normalMap:t.normalMap,roughnessMap:t.roughnessMap,roughness:1,metalness:metal,side:THREE.DoubleSide});\n"
  "  const wallMat=surfMat(wallTex,wallTex.metal),floorMat=surfMat(floorTex,Math.max(floorTex.metal,map.loc.wet?0.1:0)),ceilMat=surfMat(ceilTex,0),trimMat=new THREE.MeshStandardMaterial({color:pal.trim,roughness:0.6,metalness:0.3});\n"
  "  G.mats={wallMat,floorMat,ceilMat,trimMat};enhanceSurf(wallMat,{wall:true,su:2*WALL_H,sv:WALL_H,dep:wallTex.dep});enhanceSurf(floorMat,{su:FLOOR_S,sv:FLOOR_S,dep:floorTex.dep,wet:!!map.loc.wet});enhanceSurf(ceilMat,{su:FLOOR_S,sv:FLOOR_S,dep:ceilTex.dep});\n  ")
s = cut(s, "const ltex=map.loc.tex||{};", "const wallGeo=new THREE.BoxGeometry", NEW_MATS, 'mats')
wr('p4.js', s)
print('patched')

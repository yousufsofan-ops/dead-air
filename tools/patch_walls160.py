# walls v160: realistic wall surfaces.
# Old walls: one 512px colour canvas stretched over every wall piece (so it smeared with wall length) and reused as its own bump map.
# New: per-site wall texture = 2*WALL_H wide x WALL_H tall in real metres (top = ceiling), built from a height field into
# colour + normal + roughness maps; U comes from world position so it never stretches and runs unbroken across wall pieces.
# Idempotent. Run from dead-air/:  python tools/patch_walls160.py && python build.py
import io, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def rd(n): return io.open(os.path.join(ROOT, 'src', n), encoding='utf-8').read()
def wr(n, s): io.open(os.path.join(ROOT, 'src', n), 'w', encoding='utf-8', newline='').write(s)
def rep(s, a, b, tag):
    if b in s: return s
    assert s.count(a) == 1, (tag, s.count(a))
    return s.replace(a, b)

WALL_JS = r'''/* ---- walls v160: the texture is 2*WALL_H x WALL_H metres, top of the canvas = ceiling. Colour, normal and roughness all come from one height field. ---- */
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
  /* per pixel: noise into colour and height, roughness from the height, then the normal map from the finished height */
  const ci=x.getImageData(0,0,W,HH),cd=ci.data,hd=h.getImageData(0,0,W,HH).data,Hf=new Float32Array(W*HH),rc=mk(),rx=rc.getContext('2d'),ri=rx.createImageData(W,HH),rdt=ri.data;
  const lat=(px,py)=>{const a=new Float32Array(px*(py+1));for(let i=0;i<a.length;i++)a[i]=R();return (u,v)=>{u*=px;v*=py;const x0=Math.floor(u),y0=Math.floor(v);let fx=u-x0,fy=v-y0;fx=fx*fx*(3-2*fx);fy=fy*fy*(3-2*fy);const xa=x0%px,xb=(x0+1)%px,r0=y0*px,r1=r0+px;return (a[r0+xa]*(1-fx)+a[r0+xb]*fx)*(1-fy)+(a[r1+xa]*(1-fx)+a[r1+xb]*fx)*fy;};};
  const L0=lat(6,3),L1=lat(14,7),L2=lat(36,18),F0=lat(128,64),F1=lat(320,160);
  for(let j=0,i=0;j<HH;j++){const v=j/HH;for(let k=0;k<W;k++,i++){const u=k/W,n1=L0(u,v)*0.5+L1(u,v)*0.3+L2(u,v)*0.2-0.5,n2=F0(u,v)*0.6+F1(u,v)*0.4-0.5,n3=R()-0.5,h0=hd[i*4];
    let t=(h0-105)/65;t=t<0?0:t>1?1:t;t=t*t*(3-2*t);
    rdt[i*4+1]=255*Math.max(0.04,Math.min(1,P.rj+(P.rf-P.rj)*t+n1*0.3+n2*0.12));rdt[i*4+3]=255;
    Hf[i]=h0/255+n1*P.k1+n2*P.k2+n3*P.k2*0.25;
    const m=1+n1*P.m1*2+n2*P.m2+n3*P.m2*0.6;cd[i*4]*=m;cd[i*4+1]*=m;cd[i*4+2]*=m;}}
  const nc2=mk(),nx2=nc2.getContext('2d'),ni=nx2.createImageData(W,HH),nd=ni.data,s=P.str;
  for(let j=0,i=0;j<HH;j++){const ju=j>0?-W:0,jd=j<HH-1?W:0;for(let k=0;k<W;k++,i++){const dx=(Hf[k<W-1?i+1:i+1-W]-Hf[k>0?i-1:i-1+W])*s,dy=(Hf[i+jd]-Hf[i+ju])*s,il=1/Math.sqrt(dx*dx+dy*dy+1);nd[i*4]=(-dx*il*0.5+0.5)*255;nd[i*4+1]=(dy*il*0.5+0.5)*255;nd[i*4+2]=(il*0.5+0.5)*255;nd[i*4+3]=255;}}
  x.putImageData(ci,0,0);rx.putImageData(ri,0,0);nx2.putImageData(ni,0,0);
  const T=c=>{const t=new THREE.CanvasTexture(c);t.wrapS=THREE.RepeatWrapping;t.wrapT=THREE.ClampToEdgeWrapping;t.anisotropy=8;return t;};
  return {map:T(cc),normalMap:T(nc2),roughnessMap:T(rc),metal:P.metal};}
/* wall U from world position: never stretched, and continuous from one wall piece to the next */
function enhanceWall(mat){mat.onBeforeCompile=sh=>{sh.vertexShader=sh.vertexShader.replace('#include <uv_vertex>','#include <uv_vertex>\n{vec4 wpU=vec4(position,1.0);vec3 nU=normal;\n#ifdef USE_INSTANCING\nwpU=instanceMatrix*wpU;nU=mat3(instanceMatrix)*nU;\n#endif\nwpU=modelMatrix*wpU;nU=normalize(mat3(modelMatrix)*nU);if(abs(nU.y)<0.5)vUv.x=(wpU.x*abs(nU.z)+wpU.z*abs(nU.x))/'+(2*WALL_H).toFixed(2)+';}');};mat.needsUpdate=true;}
'''

s = rd('p4.js')
s = rep(s, "function hex(c){return '#'+c.toString(16).padStart(6,'0');}", WALL_JS + "function hex(c){return '#'+c.toString(16).padStart(6,'0');}", 'walljs')
s = rep(s, "const wallTex=mkTex(ltex.wall||'panel',hex(pal.wall)),floorTex=",
        "if(G.wallTex)for(const tk of ['map','normalMap','roughnessMap'])G.wallTex[tk].dispose();const wallTex=G.wallTex=mkWallTex(ltex.wall||'block',pal.wall,map.seed),floorTex=", 'walltex')
s = rep(s, "wallTex.repeat.set(1,1);floorTex.repeat.set(1,1);", "/*walls160*/floorTex.repeat.set(1,1);", 'repeat')
s = rep(s, "const wallMat=new THREE.MeshStandardMaterial({map:wallTex,bumpMap:wallTex,bumpScale:0.03,roughness:0.86,metalness:0.04,side:THREE.DoubleSide})",
        "const wallMat=new THREE.MeshStandardMaterial({map:wallTex.map,normalMap:wallTex.normalMap,roughnessMap:wallTex.roughnessMap,roughness:1,metalness:wallTex.metal,side:THREE.DoubleSide})", 'wallmat')
s = rep(s, "enhanceSurface(wallMat,false);", "enhanceWall(wallMat);", 'enh')
wr('p4.js', s)

s = rd('p2.js')
s = rep(s, "{id:'orbital',name:", "{id:'orbital',tex:{wall:'panel'},name:", 'orbital')  # the old default was 'panel'; the new default is painted block
wr('p2.js', s)
print('patched')

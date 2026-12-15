# decals v200: blood and decorations.
# Blood was 14 overlapping ellipses on a 256px canvas. Now every blood decal is grown from a thickness field (so shapes merge
# like liquid) and comes with relief and wetness: pools, impact splatters with cast-off streaks, drag trails, boot-print trails,
# wall hits that run down, smeared handprints, and drops/splatters under the player when they are hurt.
# Decorations: notices and posters, metal signs, scratched tallies, cobwebs in ceiling corners, mould and soot on walls.
# A fixed set of variants per kind is generated once per session and reused. Idempotent.
# Run from dead-air/:  python tools/patch_decals200.py && python build.py
import io, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def rd(n): return io.open(os.path.join(ROOT, 'src', n), encoding='utf-8').read()
def wr(n, s): io.open(os.path.join(ROOT, 'src', n), 'w', encoding='utf-8', newline='').write(s)
def rep(s, a, b, tag):
    if b in s: return s
    assert s.count(a) == 1, (tag, s.count(a))
    return s.replace(a, b)

JS = r'''/* ---- decals v200 ---- */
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
function buildDecals(map,k,lay,grp,y){try{const seed=(map.seed!==undefined?map.seed:(G.mission&&G.mission.seed!==undefined?G.mission.seed:1));const rng=mulberry(seed*7+k*7919+13),ri2=n=>Math.floor(rng()*n);if(k===0)G.bloodFx=[];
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
'''

s = rd('p4.js')
i = s.index("function buildDecals(map,k,lay,grp,y){"); j = s.index("function buildHazards(map,k,lay,grp,y)")
if 'function bloodTex(' not in s: s = s[:i] + JS + s[j:]
s = rep(s, "P.hurtT=1;P.kick=1;", "P.hurtT=1;P.kick=1;if(amt>=6&&src!=='gas'){try{spawnBlood(P.pos.x+(Math.random()-0.5)*0.5,P.pos.z+(Math.random()-0.5)*0.5,P.k,amt>=25?'splat':'drops',amt>=25?1.1:0.45+Math.random()*0.3);}catch(e){}}", 'hurt')
wr('p4.js', s)
print('patched')

"""Title backdrop, daily contract, payout count-up, onboarding gating."""
import os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'src')
def rd(f): return open(os.path.join(SRC, f), encoding='utf-8').read()
def wr(f, s): open(os.path.join(SRC, f), 'w', encoding='utf-8').write(s)
def rep(fn, a, b):
    s = rd(fn)
    if b in s: print('already', fn, a[:40]); return
    if a not in s: raise SystemExit('MISSING in ' + fn + ': ' + a[:90])
    wr(fn, s.replace(a, b, 1))

# ---- title: the garage scene drifts behind the menu ----
rep('p1.html', "#title{background:radial-gradient(ellipse at 50% 30%,#182027 0%,#0a0c0e 60%);text-align:center}",
              "#title{background:radial-gradient(ellipse at 50% 30%,rgba(24,32,39,.5) 0%,rgba(10,12,14,.82) 70%);text-align:center}")
rep('p7.js', "if(G.state==='hub')hubTick(dt);else if(G.state==='play'){", "if(G.state==='title'&&G.hub)titleTick(dt);else if(G.state==='hub')hubTick(dt);else if(G.state==='play'){")
rep('p7.js', "function hubTick(dt){", "function titleTick(dt){const h=G.hub;h.t+=dt;h.av.mixer.update(dt);const t=h.t;G.cam.position.set(Math.sin(t*0.045)*4.5,1.5+Math.sin(t*0.11)*0.25,6.5+Math.cos(t*0.045)*1.8);G.cam.lookAt(1.2,1.1,-2.2);if(G.scene&&G.scene.fog)G.scene.fog.density=0.05+Math.sin(t*0.3)*0.012;renderFrame();}\nfunction hubTick(dt){")
# ---- daily contract ----
rep('p2.js', "if(S.lastDied===undefined)S.lastDied=false;", "if(S.lastDied===undefined)S.lastDied=false;if(S.daily===undefined)S.daily=null;")
rep('p7.js', "const list=[];for(let i=0;i<3;i++)list.push(genContract(rng,'standard'));if(S.baseLv>=5)list.unshift(zeroContract());",
            "const list=[];for(let i=0;i<3;i++)list.push(genContract(rng,'standard'));if(S.missions<1){const small=unlockedLocs().slice().sort((a,b)=>((a.layers||2)*10+(a.size||0))-((b.layers||2)*10+(b.size||0)))[0];const r2=mulberry(hashStr('first-'+S.baseLv));for(let i=0;i<60;i++){const c=genContract(r2,'standard');if(c.locId===small.id&&c.diffId==='easy'){list[0]=c;break;}}}\n  {const drng=mulberry(hashStr('daily-'+dayId()));const dc=genContract(drng,'standard');dc.daily=true;dc.seed=hashStr('dailyseed-'+dayId())%1e9;dc.dailyId=dayId();list.unshift(dc);}if(S.baseLv>=5)list.unshift(zeroContract());")
rep('p7.js', "t.push('🏢 '+loc.layers+' floors');", "if(c.daily)t.push('📅 DAILY · same site and seed for everyone today'+(S.daily&&S.daily.id===dayId()&&S.daily.best?' · your best '+fmt(S.daily.best)+' cr':''));t.push('🏢 '+loc.layers+' floors');")
rep('p7.js', "if(!r.failed)S.extracts++;", "if(!r.failed)S.extracts++;if(G.mission&&G.mission.contract&&G.mission.contract.daily){const cur=(S.daily&&S.daily.id===dayId())?S.daily.best:0;S.daily={id:dayId(),best:Math.max(cur,r.failed?0:r.grand)};}")
# ---- results: the payout counts up ----
rep('p7.js', "<span>TEAM PAYOUT</span><b class=\"amb\">'+fmt(r.grand)+' cr</b></div>';", "<span>TEAM PAYOUT</span><b class=\"amb\" id=\"payoutN\" data-n=\"'+r.grand+'\">0 cr</b></div>';")
rep('p7.js', "resP').innerHTML=h;$('bHubBack').onclick=", "resP').innerHTML=h;animatePayout();$('bHubBack').onclick=")
rep('p7.js', "function showResultsNow(r){", "function animatePayout(){const el=$('payoutN');if(!el)return;const n=+el.dataset.n||0;if(n<=0){el.textContent=fmt(n)+' cr';return;}const t0=performance.now(),dur=1400;let lastTick=0;const step=()=>{const u=Math.min(1,(performance.now()-t0)/dur);const e=1-Math.pow(1-u,3);el.textContent=fmt(Math.round(n*e))+' cr';if(u<1){if(performance.now()-lastTick>70){lastTick=performance.now();Aud.tone(900+u*600,0.03,'square',0.025);}requestAnimationFrame(step);}else{el.style.transform='scale(1.15)';el.style.transition='transform .25s';setTimeout(()=>el.style.transform='',260);Aud.ui('cash');}};requestAnimationFrame(step);}\nfunction showResultsNow(r){")
# ---- onboarding: deep tabs appear after the first extraction ----
rep('p7.js', "function enterHub(){G.state='hub';showScreen('hub');", "function enterHub(){G.state='hub';showScreen('hub');for(const b of document.querySelectorAll('#hubNav button')){const pane=b.dataset.pane;b.style.display=(S.extracts<1&&['shop','locker','base','archive'].indexOf(pane)>=0)?'none':'';}")

r = subprocess.run([sys.executable, os.path.join(ROOT, 'build.py')], capture_output=True, text=True, encoding='utf-8', errors='replace')
print(r.stdout.strip() or r.stderr.strip())
if r.returncode: sys.exit(1)

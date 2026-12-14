"""UI v150 'work order' JS side. Idempotent. Run from dead-air/:  python tools/patch_ui150.py
(src/p1.html holds the stylesheet and static markup; this only touches markup built in JS.)"""
import re, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
R = lambda f: open('src/' + f, encoding='utf-8').read()
W = lambda f, s: open('src/' + f, 'w', encoding='utf-8', newline='').write(s)


def rep(s, a, b, tag):
    if b in s:
        return s
    assert s.count(a) == 1, (tag, s.count(a))
    return s.replace(a, b)


def block(s, start, end, new, tag):
    """replace everything from `start` up to (not including) `end`"""
    i = s.index(start)
    j = s.index(end, i)
    return s[:i] + new + s[j:]


p7 = R('p7.js')
p6 = R('p6.js')

# ---- contract board: job list + work order ----
CARD = r'''function dangerMeter(n){return '<span class="dm'+(n>=4?' hot':'')+'" title="Danger '+n+' of 5">'+'<i class="on"></i>'.repeat(n)+'<i></i>'.repeat(Math.max(0,5-n))+'</span>';}
function jobRow(c,sel,i){const loc=LOCS.find(l=>l.id===c.locId),d=DIFFS[c.diffId];return '<div class="job'+(sel?' sel':'')+'" data-c="'+esc(JSON.stringify(c)).replace(/"/g,'&quot;')+'"><span class="no">'+String(i+1).padStart(2,'0')+'</span><div><div class="nm">'+esc(loc.name)+'</div><div class="mt">'+dangerMeter(c.danger)+'<span>'+d.n+(c.daily?' · daily':'')+(loc.zero?' · final':'')+'</span></div></div><div class="py">'+fmt(c.pay)+' cr</div></div>';}
function contractCard(c,sel,foot){const loc=LOCS.find(l=>l.id===c.locId),d=DIFFS[c.diffId];const wk=c.weekly?WEEKLY.find(w=>w.id===c.weekly):null;
  const cond=[];if(loc.wet)cond.push('Flooded');if(loc.dark)cond.push('Unlit');if(loc.cold)cond.push('Freezing');if(loc.lowG)cond.push('Low gravity');if(loc.fog)cond.push('Fog');
  const notes=[];if(loc.zero)notes.push('Final site'+(S.zeroBest?' · best '+mmss(S.zeroBest):'')+(S.ending?' · done':''));if(c.daily)notes.push('Daily: same site and seed for everyone today'+(S.daily&&S.daily.id===dayId()&&S.daily.best?' · your best '+fmt(S.daily.best)+' cr':''));if(wk)notes.push(wk.n+': '+wk.d);
  return '<div class="wo"><div class="hd"><span class="eyebrow">Work order '+String(c.seed).slice(-5)+'</span><span class="eyebrow">Danger '+dangerMeter(c.danger)+'</span></div><h4>'+esc(loc.name)+'</h4><div class="ds">'+esc(loc.desc)+'</div>'+
  '<dl><dt>Objective</dt><dd>'+esc(c.objective.text)+'</dd><dt>Site</dt><dd>'+loc.layers+' floors · '+d.n+' · '+c.mode.toUpperCase()+'</dd><dt>Conditions</dt><dd>'+(cond.join(' · ')||'Nothing unusual on file')+'</dd>'+(c.optionals.length?'<dt>Bonuses</dt><dd>'+c.optionals.map(o=>o.n+' <span class="amb mono">+'+Math.round(o.b*100)+'%</span>').join(' · ')+'</dd>':'')+(notes.length?'<dt>Notes</dt><dd class="amb">'+notes.map(esc).join('<br>')+'</dd>':'')+'</dl>'+
  '<div class="tot"><div><span class="eyebrow">Expected haul</span><b>~'+fmt(c.expected)+' cr</b></div><div><span class="eyebrow">Contract pay</span><b class="amb">'+fmt(c.pay)+' cr</b></div>'+(foot||'')+'</div></div>';}
'''
if 'function jobRow(' not in p7:
    p7 = block(p7, 'function contractCard(c,sel){', '/* ================= HUB ================= */', CARD, 'card')

BOARD = r'''function renderContracts(){const p=$('hubPane');const isClient=MP.on&&!MP.host;const pick=c=>{selContract=c;if(MP.on&&MP.host&&MP.lobby){MP.lobby.contract=selContract;bcast({t:'lobby',l:MP.lobby});}};
  if(!selContract&&!isClient&&offers&&offers.length)pick(offers[0]);const cur=selContract||(offers&&offers[0]);
  let h='<div class="panel"><h2>Contract Board</h2><div class="dim" style="font-size:13px;margin:-6px 0 14px">Pick a job. Deeper sites pay more and forgive less. '+(isClient?'<span class="amb">The host picks the contract.</span>':'')+'</div><div class="cb"><div class="jobs">';
  offers.forEach((c,i)=>{h+=jobRow(c,selContract&&selContract.seed===c.seed,i);});
  h+='</div>'+(cur?contractCard(cur,true,'<div class="go"><button class="btn" id="bRefresh">New board · 500 cr</button><button class="btn pri" id="bGo" '+(selContract&&!isClient?'':'disabled')+'>'+(MP.on?'Crew lobby':'Deploy')+'</button></div>'):'')+'</div></div>';p.innerHTML=h;
  if(!isClient)for(const c of p.querySelectorAll('.job'))c.onclick=()=>{pick(JSON.parse(c.dataset.c));Aud.ui('click');renderContracts();};
  if($('bGo'))$('bGo').onclick=()=>{if(!selContract)return;if(MP.on){hubPane='crew';renderHub();}else startMission(selContract,selContract.seed);};
  if($('bRefresh'))$('bRefresh').onclick=()=>{if(S.credits<500)return;S.credits-=500;S.missions+=0.001;save();offers=buildContracts();selContract=null;renderHub();};}
'''
if 'const pick=c=>{selContract=c' not in p7:
    p7 = block(p7, 'function renderContracts(){', 'function renderCrew(){', BOARD, 'board')

# ---- pockets: text slots, no icons ----
INV = r'''function updateInv(){const el=$('inv');let h='';const cap=pocketCap();let used=0;for(let i=0;i<P.pockets.length;i++){const o=G.objById[P.pockets[i]];if(!o)continue;used+=pocketCost(o);h+='<div class="slot"'+(o.sz>=1?' style="width:118px"':'')+'><span class="k">'+(i+1)+(o.sz>=1?' · 2 SLOTS':'')+'</span><div class="nm rar-'+RARITY[o.rar||0]+'">'+esc(o.name||'')+'</div><div class="v">'+(o.value?fmt(o.value):'')+'</div></div>';}for(let i=used;i<cap;i++){h+='<div class="slot mt"><span class="k">'+(P.pockets.length+1+(i-used))+'</span></div>';}
  const ho=P.hands&&G.objById[P.hands];h+='<div class="slot hands'+(ho?' sel':'')+'"><span class="k">HANDS</span>'+(ho?'<div class="nm rar-'+RARITY[ho.rar||0]+'">'+esc(ho.name||ho.prop||'')+'</div><div class="v">'+(ho.value?fmt(ho.value)+' cr':'')+(ho.sz>=2?' · heavy':'')+'</div><div class="dim" style="font-size:9px" id="handHint">'+(canPocket(ho)?'RMB / '+(P.pockets.length+1)+' to pocket':(ho.sz>=2?'too big to pocket':'pockets full'))+'</div>':'')+'</div>';
  h+='<div class="slot"><span class="k">KIT</span><div class="kit">MED <b>'+P.medkits+'</b><br>FLR <b>'+P.flares+'</b><br>BAT <b>'+P.spare+'</b></div></div>';el.innerHTML=h;$('carryT').textContent='CARRY '+carryWeight().toFixed(0)+'kg';}
'''
if 'class="slot mt"' not in p7:
    p7 = block(p7, 'function updateInv(){', 'function updateVanHud(){', INV, 'inv')

# ---- compass tape (runs every frame, before the 10 Hz HUD throttle) ----
TAPE = r'''function compassTape(){const st=$('cStrip');if(!st||!G.map||!G.map.van)return;if(!st.firstChild){let h='';for(let r=0;r<3;r++)for(const d of ['N','NE','E','SE','S','SW','W','NW'])h+='<span'+(d.length===1?' class="c"':'')+'>'+d+'</span>';st.innerHTML=h;}
  const hd=((-P.yaw*180/Math.PI)%360+360)%360;st.style.transform='translateX('+(-360-hd/45*60).toFixed(1)+'px)';const m=G.map;let a=Math.atan2(m.van.x-P.pos.x,-((m.van.z-2)-P.pos.z))*180/Math.PI-hd;a=((a%360+540)%360)-180;const vx=150+a/45*60,cv=$('cVan');cv.style.left=Math.max(4,Math.min(296,vx)).toFixed(1)+'px';cv.className=(vx<4||vx>296)?'off':'';}
'''
if 'function compassTape(' not in p7:
    p7 = p7.replace('function updateHud(dt){', TAPE + 'function updateHud(dt){compassTape();', 1)

# ---- key-cap prompts ----
p7 = rep(p7, "pr.textContent='['+kn('interact')+'] '+t.label;", "pr.innerHTML='<span class=\"kb\">'+esc(kn('interact'))+'</span> '+esc(t.label);", 'prompt')
p7 = rep(p7, "$('prompt').textContent='['+kn('flashlight')+'] Answer the phone?';", "$('prompt').innerHTML='<span class=\"kb\">'+esc(kn('flashlight'))+'</span> Answer the phone?';", 'phone')

# ---- results: pay slip ----
p7 = rep(p7, """let h='<h2>'+(r.failed?'☠ NOBODY CAME BACK':(r.tutorial?'📋 TRAINING COMPLETE':'🚐 EXTRACTION COMPLETE'))+'</h2><div class="dim" style="font-size:12px;margin-bottom:10px">'""",
         """let h='<div class="stampR'+(r.failed?' bad':'')+'">'+(r.failed?'VOID':(r.tutorial?'PASSED':'PAID'))+'</div><div class="eyebrow">Pay slip</div><h2>'+(r.failed?'NOBODY CAME BACK':(r.tutorial?'TRAINING COMPLETE':'EXTRACTION COMPLETE'))+'</h2><div class="dim mono" style="font-size:11px;letter-spacing:.06em;margin-bottom:16px">'""", 'res')
p7 = rep(p7, """<div class="stat" style="font-size:16px"><span>TEAM PAYOUT</span>""", """<div class="stat total"><span>TEAM PAYOUT</span>""", 'payout')

# ---- data icons out of DOM text ----
p7 = re.sub(r"[A-Za-z_][A-Za-z_.\[\]]*\.ic\+' '\+", '', p7)
p7 = p7.replace("toast(a.i+' ACHIEVEMENT: '+a.n,'big')", "toast('ACHIEVEMENT: '+a.n,'big')")
p7 = p7.replace("'\">'+p.i+' '+p.n+'</button>'", "'\">'+p.n+'</button>'")

# ---- mic lamp ----
MIC = r'''function updateMicHud(){const el=$('micI');const set=(t,c)=>{const h='<i class="lamp"></i>'+t;if(el._h!==h){el._h=h;el.innerHTML=h;}el.className=c;};if(!VOICE.on){set(MP.on?'MIC OFF · N / click to enable':'MIC OFF','off');el.title=VOICE.err||'Click or press N to enable voice chat';return;}el.title='Click or press N to mute';if(VOICE.muted){set('MUTED','off');return;}const live=P.talk||P.radio.on;set(live?'ON AIR':'MIC '+(S.set.voiceMode==='ptt'?'PTT':'OPEN'),live?'live':'');const r=$('radio');r.className=P.radio.on?'tx':(r.className==='rx'?'rx':'');$('radioB').textContent=Math.round(P.radio.batt*100)+'%';r.firstChild.textContent='CH'+P.radio.ch+' · ';}
'''
if '<i class="lamp"></i>' not in p6:
    i = p6.index('function updateMicHud(){')
    j = p6.index('\n', i) + 1
    p6 = p6[:i] + MIC + p6[j:]

p7 = p7.replace('''<div class="v red">'+'☠'.repeat(contract.danger||1)+'</div>''', '''<div class="v">'+dangerMeter(contract.danger||1)+'</div>''')
W('p7.js', p7)
W('p6.js', p6)

# ---- strip emoji from interface text; pure-icon literals ('📦') stay as data ----
EMO = r'(?:[\U0001F000-\U0001FAFF☠☎⚡⚠✅☕⚙⛶⛔❓❌⌨⚛☄⚓⛓☣❄⏳⭐✨✋❤⌛⏰☀-☃☔]️?‍?)+'
HEX = {'#ffb347': '#f2a33a', '#ff4d4d': '#e5483f', '#5fd3c4': '#c9c4b6', '#7ddc7d': '#9fc08a', '#ffd27a': '#f2a33a'}
tot = 0
for f in ['p2.js', 'p3.js', 'p4.js', 'p5.js', 'p6.js', 'p7.js']:
    s = R(f)
    out = []
    last = 0
    for m in re.finditer(EMO, s):
        a = s[m.start() - 1]
        b = s[m.end()] if m.end() < len(s) else ''
        if a in '\'"`' and b == a:
            continue
        st, en = m.start(), m.end()
        if b == ' ':
            en += 1
        elif a == ' ' and b in '\'"`<':
            st -= 1
        out.append(s[last:st])
        last = en
        tot += 1
        if '-v' in sys.argv:
            print(f, repr(s[max(0, st - 30):m.end() + 30]))
    out.append(s[last:])
    s = ''.join(out)
    if f in ('p4.js', 'p5.js', 'p6.js', 'p7.js'):
        for k, v in HEX.items():
            s = re.sub(re.escape(k), v, s, flags=re.I)
    W(f, s)

# indicators that were a bare emoji
p7 = R('p7.js')
for a, b in [('''<span class="spk" id="spk_'+id+'"></span>''', '''<span class="spk" id="spk_'+id+'">●</span>'''),
             ('<span class="pill" title="photographed"></span>', '<span class="pill" title="photographed">PHOTO</span>'),
             ('<span class="cm"></span>', '<span class="cm">●</span>')]:
    p7 = p7.replace(a, b)
W('p7.js', p7)
print('patched; emoji stripped:', tot)

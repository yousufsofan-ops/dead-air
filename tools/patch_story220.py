# story v220: DEAD AIR gets an actual story.
# Before: 16 unconnected notes picked at random, and an ending that asserted a twist nobody had set up.
# Now:
#  - THE CASE FILE: 18 chapters, always recovered in order whichever site you are in (the first document of a run, then
#    about half of the rest, at most three a run; every document in Site Zero). Tomas Delgado of Team 14 wrote half of
#    them to "whoever is carrying this"; the rest are the founder's papers and company forms. They answer what the game
#    only hinted at: what tunes back, why every count is one over, what the company really does, what a recruit is, what
#    the four generators are for, and what to do when the radio comes on by itself.
#  - Crewmates who are nearby when a page is read get their own next chapter too.
#  - Archive: the case file, readable in order, with the gaps shown.
#  - The ending has a second outcome. With the whole file recovered you are allowed to do what the last pages tell you:
#    say nothing. Without it, you answer, because nobody told you not to.
#  - Nine new side notes; the old "last page" is retitled (its content is now part of the file).
# Idempotent. Run from dead-air/:  python tools/patch_story220.py && python build.py
import io, os, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def rd(n): return io.open(os.path.join(ROOT, 'src', n), encoding='utf-8').read()
def wr(n, s): io.open(os.path.join(ROOT, 'src', n), 'w', encoding='utf-8', newline='').write(s)
def rep(s, a, b, tag):
    if b in s: return s
    assert s.count(a) == 1, (tag, s.count(a))
    return s.replace(a, b)

STORY = [
 ('s01', 'TO WHOEVER IS CARRYING THIS', """My name is Tomás Delgado. I lead Team 14.

If you found this, I left it for you, and I left it somewhere the company doesn't look, which is anywhere without loot in it.

I've numbered these. Read them in order. They'll turn up in order, whichever site they send you to. I don't know how. I stopped asking how in March.

First thing, before anything else: count your crew.

Now count them again."""),
 ('s02', 'ROOK — NIGHT LOG, RELAY MAST 3', """12 MARCH 1979. H. ROOK, NIGHT ENGINEER.

03:12 — Carrier on the spare band. Clean tone. No ident, no programme, no source I can find. Not silence. Somebody's transmitter is on and nobody is home.

03:14 — Keyed the mic to raise them. Said hello.

03:14 — It said hello.

03:15 — Noting for the day shift that it was my voice, about a second late. Noting also that I did not say it twice."""),
 ('s03', 'DELGADO — ONE OVER', """You'll have seen the numbers by now. Forty-one in a block of forty. Seven drawn for six bunks. Sixty-one engines for sixty cars. Nine wards in a hospital that built eight.

The company calls these clerical. Every site has one. I checked nineteen.

It isn't adding a thing to the building. It's adding itself to the count. Whatever gets counted in there, heads or cars or beds, it wants to be one of them.

Okafor says that's almost sweet.

Okafor has not been to Blackwell with the lights off."""),
 ('s04', 'ROOK — LETTER TO THE BOARD, 1981', """Gentlemen,

You ask what it wants. It wants nothing. It has nothing. That is the difficulty.

Whatever we give it, it keeps. A voice, and it has a voice. A wave from across a room, and it has a face to wave with. A night nurse counting beds aloud. It understands none of it. It collects.

It cannot take. I want that understood. In two years I have not seen it take one thing that was not first offered.

So the business is simple, and it is not salvage. We are in the business of nobody answering.

— H. Rook"""),
 ('s05', 'DELGADO — WHAT WE CARRY', """Things that hum with no power. Photographs that develop late. A typewriter that's warm.

They're not cursed. They answered. Somebody left a radio on in that building in 1979, or a tape running, or a phone off the hook. It called, something picked up, and now that thing is a little bit of a receiver for ever.

We don't sell them. I followed a pallet once. It went down a freight lift at Warehouse 44 and the lift came back empty.

Down is just far from ears. That's the whole science. I asked."""),
 ('s06', 'SCREENING — FORM 9', """RETURNING PERSONNEL. COMPLETE BEFORE GLOVES ARE REMOVED.

1. How many of you went in?
2. How many of you came out?
3. If the answers differ, which one of you is surprised?
4. Present both hands, palms up.
   [ ] Prints present
   [ ] Prints absent: issue Unit, issue medication, issue contract
5. Does the employee know?
   [ ] Yes
   [ ] No (recommended)

Do not complete this form in front of the employee."""),
 ('s07', 'DELGADO — THE FIFTH', """Four of us went into Halloway. I've led this team three years. Four.

Five came up the stairs.

He was carrying loot. He was complaining about his knees. He knew the name of Mars's kid. Pruitt handed him a water and he said thanks, and I stood there doing arithmetic.

Dispatch sent a second van. Quiet people. They were kind to him. They asked him to keep his gloves on.

I asked where he goes. They said he gets a house. They said he gets a job.

They said: where did you think recruits came from?"""),
 ('s08', 'ROOK — MEMO: ON THE RETURNS, 1984', """They are not it. I am tired of saying so. It made them the way it makes a headcount come up one over: by wanting to be included, and knowing no other way.

They eat. They sleep, if dosed. They are afraid of the right things. Each believes he was hired.

And the sites do not count them twice. A return may walk a floor that would have any of us inside a minute. They are, God forgive the phrase, already on the books.

House them. Pay them. The medication keeps the carrier out of their heads; see that they take it. Number them, do not name them. It gets names from us quickly enough.

— H.R."""),
 ('s09', 'DELGADO — YOUR HANDS', """I'm not going to tell you what you are. I don't know which kind is carrying this.

But think. When did you last see your hands? The house: did you choose it? What year is the kitchen from? When you check the clock at night, what does it say? What does it say the next night?

If the answer is what I think, here is what I'd want to hear in your place. You carried this page out of a building full of things that would have taken a person apart, because you thought somebody should read it.

That isn't nothing. That's the most human thing I've seen all year.

Keep the gloves on if it helps."""),
 ('s10', 'TRANSCRIPT — TEAM 14, CHANNEL 1, SAINT HOLLOW', """OKAFOR: Delgado, say again? You're in the east stacks?
DELGADO: Negative. I'm at the van.
OKAFOR: You just called me from the east stacks.
DELGADO: Okafor. Come back up. Do not answer it.
OKAFOR: It said my name.
DELGADO: It has my voice. It doesn't have yours. Don't give it yours.
OKAFOR: ...
OKAFOR: It's asking if I'm alright.
DELGADO: Chidi. Please.
OKAFOR: I'm alright.
[second voice, same channel]: I'm alright."""),
 ('s11', 'DELGADO — IT ONLY KEEPS WHAT IT IS GIVEN', """Rook was right about one thing and I hate him for it.

It didn't take Okafor. It asked, and Okafor answered. That's the mechanism. That's all of it. The one that waves, the one that weeps, the one that uses our voices: every one of them is waiting for somebody to answer.

So the rule isn't "be quiet". Dogs are quiet. The rule is: don't answer. Not the voice from the next room. Not the wave. Not the phone.

I wrote Safety Bulletin 7. They cut the last line.

The last line was: it is lonely, and that is not your problem."""),
 ('s12', 'ROOK — ENGINEERING NOTE: THE MAST', """The mast at Zero is the door it came through, and I cannot close a door made of a frequency.

I can fill it.

Four generators. One transmitter, never to be switched off. Carrier only: no voice, no ident, no programme. Dead air, round the clock, on its own band.

A thing that is listening to nothing has nothing to repeat. The men say the generators "keep it awake". Let them. It is near enough, and it frightens them the correct amount.

If the carrier ever drops, it will have the band to itself. It will call. It will use the best voice it has.

Nobody is to answer."""),
 ('s13', 'DELGADO — DISPATCH', """Marlow has counted me out of forty-one sites. Ten, nine, eight. Best voice in the company. I've never met her.

Think about that. Every crew. Every night. For years. On a radio. In those buildings.

I'm not saying Marlow isn't real. I'm saying that by now there are two of that voice, and only one of them has a desk.

If dispatch ever offers you something that isn't on the board (a promotion, a last job, the first site) ask it something Marlow would know and a recording wouldn't.

Ask it what the weather's like."""),
 ('s14', 'CONTRACT — SITE ZERO (COPY)', """SITE: ZERO          PAY: 15,000          CREW: ANY

OBJECTIVE: Shut down the four generators, in order. Stop the Signal.

ISSUED BY: DISPATCH
AUTHORISED BY:
COUNTERSIGNED:

Clipped to the copy, in pencil:

This wasn't on the board when I came in. It was on the board when I looked again. It's in my handwriting. I didn't write it.

— D."""),
 ('s15', 'DELGADO — DAY ONE BELOW', """I took it. Of course I took it. Fifteen thousand, and the thing that has Okafor's voice is at the bottom of that site.

Mars and Pruitt came. I told them not to.

The first generator is on the ground floor. I put my hand on the lever and the whole building leaned in. That should have told me. Nothing in these places has ever wanted me to succeed.

I pulled it anyway. Then the second. Then the third.

Every light in the site came on.

Pruitt said, "Tomás, I think it's thanking us." """),
 ('s16', 'DELGADO — NINE DAYS', """The fourth lever. My hand was on it. And the radio said, in Marlow's voice: well done, Team 14. One more.

Marlow doesn't say well done.

I understood all of it at once, the way you understand a stair that isn't there. The generators aren't keeping it awake. They're keeping it busy.

I've restarted two. It takes days; the fuel is on B3 and so is everything else. Mars is gone. Pruitt's radio is still talking, in Pruitt's voice, and Pruitt isn't holding it. It's good company. That's the worst part.

One more to light.

I don't think I'm coming up."""),
 ('s17', 'DELGADO — IF THE BOARD OFFERS YOU ZERO', """You'll take it. I did. You'll pull all four, because the job says so and you're good at the job, and the building will let you, and the van will be waiting.

So this is for after.

On the road home the radio will come on by itself. It will be a voice you trust. It might be mine. It might be yours.

It will ask you one small thing. Are you there. Are you alright. Good night.

Give it nothing. Not a word. Not a breath on the channel. Count the seconds if you need something to do.

That is the only thing Rook ever really sold, and it's the name on the side of the van."""),
 ('s18', 'DELGADO — COUNT THEM AGAIN', """Last one. The pencil's nearly gone.

I keep thinking about the fifth man at Halloway. The one with the knees. He never once asked what he was. He asked if Mars's kid got into the school.

It makes them by wanting to be counted. Fine. So count them. Count whoever is holding this page.

You were one over. So what. Somebody was always going to be the extra one. Be a good one.

Now get your crew to the van. Count them.

Count them again.

— Tomás Delgado, Team 14"""),
]

SIDE = [
 ('n_marlow', 'DISPATCH — DESK LOG (PRIVATE)', """Counted out nine crews tonight. Seven came back on the board.

I've started writing the weather at the top of every page. Rain. Rain. Fog. Rain. Nobody asked me to. It's the one thing on this desk that I'm sure I'm the one saying.

Heard myself on Channel 2 at 03:12, clearing a crew I never dispatched.

Rain."""),
 ('n_unit', 'UNIT INSPECTION — 0312', """Clocks: 4, all showing 03:12. Compliant.
Calendar: 1979. Compliant.
Medication: 2 nightly, taken. Compliant.
Crew photograph: present. Occupant has not asked who the others are.

Occupant asked the inspector what year it is. Inspector did not record an answer and has been reminded not to give one.

Occupant is a good worker. Recommend no changes."""),
 ('n_intern', 'TIMESHEET — "THE INTERN"', """Start date: [left blank by employee]
Department: [left blank by employee]
Supervisor: "the tall one?"

Hours this week: 168
Hours last week: 168

Payroll note: we have no record of hiring him. He was at a desk on B1 one morning with a lanyard. The lanyard is real. We checked.

He is paid in credits. Do not explain credits to him."""),
 ('n_mars', 'MARS — VOICE MEMO (TRANSCRIBED)', """Hey, bug. It's Dad. I'm on a job so I can't call properly.

I'm leaving this on the tape so you've got it. If you ever hear me on a radio and I don't call you bug, that's not me, okay? That's our rule. Bug or it's not me.

Got your school letter. I'm so proud I told a man I don't even know.

Be good for your mum."""),
 ('n_pruitt', 'PRUITT — WRITTEN ON THE BACK OF SAFETY BULLETIN #7', """Delgado says don't answer. Fine.

But I've been doing this six years and I'll tell you what nobody puts in a bulletin: it only ever asks kind things. Are you there. Are you alright. Do you need help.

Nobody else in this company has asked me that once."""),
 ('n_ashfall', 'ASHFALL PRIMARY — CLASS REGISTER', """Enrolled: 22.
Present Monday: 23.
Present Tuesday: 23.
Present Wednesday: 23.

The new one sits at the back. It answers to every name I call, a moment after the child does.

I have stopped calling the register out loud. I mark it by looking."""),
 ('n_halloway', 'HALLOWAY OBSERVATORY — OBSERVER\'S NOTE', """The Director asks why I have depressed the instrument forty degrees below the horizon.

I have not. I come in each evening and it is pointed down again.

I no longer think it is looking at anything. A dish that size is not only for seeing with.

I think it is listening down."""),
 ('n_vending', 'VENDING MACHINE — SERVICE TAG', """Last stocked: never.
Last emptied: never.
Coins accepted: none.
Accepts: anything you were going to carry out anyway.

Engineer's note: it isn't plugged in. I plugged it in. It unplugged itself. I'm leaving it. It gave me a battery and I feel we understand each other."""),
 ('n_gloves', 'UNIFORM STORES — NOTICE', """Gloves are company issue and are to be worn at all times on site, in the van, and in your Unit.

This is for your safety.

Employees asking "safety from what" will be referred to Screening, who will explain it to them once."""),
]

s = rd('p2.js')
story_js = "const STORY=" + json.dumps([{'id': i, 't': t, 'b': b} for i, t, b in STORY], ensure_ascii=False) + ";\n"
side_js = "".join(" " + json.dumps({'id': i, 't': t, 'b': b}, ensure_ascii=False) + ",\n" for i, t, b in SIDE)
if 'const STORY=' not in s:
    s = rep(s, "const LORE=[\n", story_js + "const LORE=[\n" + side_js, 'story')
s = rep(s, "{id:'memo12',t:'THE LAST PAGE',", "{id:'memo12',t:'UNSIGNED — FOUND IN A FREIGHT LIFT',", 'memo12')
s = rep(s, "{id:'lore5',n:'READER',d:'Recover 5 different documents.',i:'📄'},",
        "{id:'lore5',n:'READER',d:'Recover 5 different documents.',i:'📄'},\n {id:'casefile',n:'THE WHOLE FILE',d:'Recover all 18 pages of the case file.',i:'🗂'},\n {id:'quiet',n:'DEAD AIR',d:'When it called, you gave it nothing.',i:'📻'},", 'ach')
wr('p2.js', s)

s = rd('p4.js')
STORY_FN = r'''/* ---- story v220: the case file is recovered in order, whichever document you pick up ---- */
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
'''
i = s.index("function readDoc(d){"); j = s.index("function useHatch(){")
if 'function storyNext(' not in s: s = s[:i] + STORY_FN + s[j:]
wr('p4.js', s)

s = rd('p6.js')
s = rep(s, "case 'doc':{const dd=G.docs.find(x=>x.id===d.id);if(dd){dd.read=true;if(dd.mesh)dd.mesh.visible=false;}break;}",
        "case 'doc':{const dd=G.docs.find(x=>x.id===d.id);if(dd&&!dd.read){dd.read=true;if(dd.mesh)dd.mesh.visible=false;storyShared();}break;}", 'docev')
s = rep(s, "case 'doc':{const dd=G.docs.find(x=>x.id===a.id);if(dd){dd.read=true;if(dd.mesh)dd.mesh.visible=false;bcast({t:'ev',k:'doc',id:a.id});",
        "case 'doc':{const dd=G.docs.find(x=>x.id===a.id);if(dd){dd.read=true;if(dd.mesh)dd.mesh.visible=false;storyShared();bcast({t:'ev',k:'doc',id:a.id});", 'docact')
wr('p6.js', s)

s = rd('p7.js')
# closing a document in the hub must not grab the mouse
s = rep(s, "if(G.paused==='doc'){$('docScr').classList.remove('on');G.paused=false;requestLock();e.preventDefault();return;}",
        "if(G.paused==='doc'){$('docScr').classList.remove('on');G.paused=false;if(G.state==='play')requestLock();e.preventDefault();return;}", 'close')
# archive: the case file
CASE_UI = r'''function caseFileHtml(){const n=storyCount();let h='<h3>Case file ('+n+' / '+STORY.length+')</h3><div class="dim" style="font-size:12px;margin:-4px 0 8px">Pages turn up in order, in whatever you pick up on a job. '+(n<STORY.length?'Recover all of it before you take Site Zero.':'You have all of it. You know what to do when the radio comes on.')+'</div><div class="grid g2">';
  STORY.forEach((c,i)=>{const got=S.story&&S.story[c.id];h+='<div class="ach'+(got?' got':' lock')+'"'+(got?' style="cursor:pointer" onclick="openCase('+i+')"':'')+'><div class="i" style="background:none;border:0;color:var(--amber);font-family:var(--mono);font-size:13px;width:24px">'+String(i+1).padStart(2,'0')+'</div><div><b style="font-size:12px">'+(got?esc(c.t):'— not recovered —')+'</b>'+(got?'<div class="dim" style="font-size:11px">read</div>':'')+'</div></div>';});
  h+='</div>';const notes=LORE.filter(l=>S.lore[l.id]);h+='<h3>Loose pages ('+notes.length+' / '+LORE.length+')</h3><div class="grid g2">';for(const l of notes)h+='<div class="ach got" style="cursor:pointer" onclick="openNote(\''+l.id+'\')"><div class="i" style="background:none;border:0;color:var(--amber);font-family:var(--mono);font-size:13px;width:24px">·</div><div><b style="font-size:12px">'+esc(l.t)+'</b></div></div>';
  if(!notes.length)h+='<div class="dim" style="font-size:12px">None yet. Documents are the pale sheets on desks and floors: pick them up with E.</div>';return h+'</div>';}
'''
s = rep(s, "function renderArchive(){", CASE_UI + "function renderArchive(){", 'caseui')
s = rep(s, "(S.ending?' · The Signal is down.':'')+'</div>':'')+'<h3>Achievements (", "(S.quiet?' · It called. Nobody answered.':S.ending?' · The Signal is down.':'')+'</div>':'')+caseFileHtml()+'<h3>Achievements (", 'archive')
# the board
s = rep(s, "if(loc.zero)notes.push('Final site'", "if(loc.zero&&S.story&&S.story.s14)notes.push('This was not on the board when you came in');if(loc.zero)notes.push('Final site'", 'board')
# home
s = rep(s, "function homeNoteText(){const p=S.prestige||0;if(S.ending)", "function homeNoteText(){const p=S.prestige||0;if(S.quiet&&!S.ending)return 'GOOD.\\nSAY NOTHING.\\nTHE WEATHER\\nIS RAIN.\\n- MARLOW';if(S.ending)", 'note')
s = rep(s, "fn:()=>{homeSub('03:12. It has said 03:12 since you got home.');", "fn:()=>{homeSub(S.quiet&&!S.ending?'03:13. It has never said that before.':'03:12. It has said 03:12 since you got home.');", 'clock')
# the ending
i = s.index("function playEnding(){"); j = s.index("if(!S.ending){S.ending=true;save();", i)
ENDING = r'''function playEnding(){showScreen('ending');G.state='ending';const T=$('endTxt'),C=$('endCred');T.innerHTML='';C.innerHTML='';$('bEndBack').style.display='none';Aud.stopAmb();Aud.musicSet(0);$('bEndBack').onclick=()=>{Aud.ui('click');enterHub();};
  const full=storyNext()<0,tm=[],at=(fn,d)=>tm.push(setTimeout(fn,d)),say=(html,d)=>at(()=>{T.innerHTML=html;},d),dim=s=>'<span class="dim" style="font-size:16px">'+s+'</span>';
  const voice=()=>{Aud.radioStatic(2,0.35);setTimeout(()=>{Aud.radioClick();if(VOICE.clips&&VOICE.clips.length)echoPlayClip(null,true,1);else Aud.play('vo_radio_1',null,1,{noVar:true,lp:2600,dest:Aud.voiceBus});},1200);};
  const credits=(line,d)=>at(()=>{C.innerHTML='DEAD AIR<br><span class="dim">a recovery simulation</span><br><br>'+esc(MP.name||'You')+' · crew of '+(MP.on?Object.keys(MP.players).length:1)+'<br>Site Zero cleared in '+mmss(S.zeroBest)+'<br><br>Qurosas Inc.<br><span class="dim">'+line+'</span>';$('bEndBack').style.display='inline-block';},d);
  at(()=>{Aud.noise(6,0.25,null,{f:150,a:1});Aud.tone(48,6,'sawtooth',0.08,null,{lp:120});},300);
  say('The van pulls away.',1500);say('Nobody looks back.',5000);at(voice,8000);say(dim('[the radio comes on by itself]'),8500);say('"Recovery team. Are you there?"<br>'+dim('It is a voice you trust.'),12500);
  /* ANSWER: the only ending you can reach if nobody told you not to */
  const answer=()=>{tm.forEach(clearTimeout);tm.length=0;C.innerHTML='';T.innerHTML='You answer.';
    say(full?'You knew. You answered anyway.':'Of course you answer. Nobody told you not to.',3200);say('It only keeps what it is given.',7000);say('',10200);
    say('<span style="color:#e04040;font-size:30px;letter-spacing:.35em">YOU ARE NOW PART OF US</span>',11500);at(()=>{Aud.tone(40,4,'sine',0.5);Aud.sting&&Aud.sting('scare');},11500);
    credits('The company thanks you for your service. The company will be in touch.'+(full?'':'<br><br>Case file: '+storyCount()+' of '+STORY.length+' pages. There was something you were not told.'),17000);
    if(!S.ending){S.ending=true;save();at(()=>{ach('ending');grantCos('Outfit_Company','company issue',true);grantCos('Face_Company','company issue',true);grantCos('Acc_Badge','company issue',true);toast('◆ Company Man set unlocked in the Locker. Your name tag carries the badge now.','big');},18500);}};
  if(!full){at(answer,16500);return;}
  /* the whole file is in the Archive, so the choice is yours: the right move is to do nothing at all */
  at(()=>{C.innerHTML='<button class="btn" id="bEndAnswer" style="margin-top:8px">Answer it</button><div class="dim" style="font-size:12px;margin-top:10px">or keep your hand off the radio</div>';const b=$('bEndAnswer');if(b)b.onclick=answer;},14500);
  say('"Are you alright?"<br>'+dim('Pruitt\'s voice, now.'),19000);at(voice,23500);say('"Count your crew for me."<br>'+dim('Delgado\'s.'),24500);say('"Good night."<br>'+dim('Yours.'),30000);
  say('You count instead. One. Two.',35500);say('Three hundred and twelve.',40500);
  at(()=>{C.innerHTML='';T.innerHTML='The channel is empty.';},45000);say('',49000);
  say('<span style="font-size:34px;letter-spacing:.5em">DEAD AIR</span>',50500);at(()=>{Aud.tone(220,3,'sine',0.12);},50500);
  credits('By morning the generators at Site Zero are running again. Dispatch says no crew was sent.<br><br>The clock in Unit 0312 reads 03:13.',56500);
  at(()=>{if(!S.quiet){S.quiet=true;save();}ach('quiet');},57500);}
'''
if "const full=storyNext()<0" not in s:
    tail = "else enterHub();};}\n"; k = s.index(tail, i) + len(tail)   # the old function ends with the back button's handler
    s = s[:i] + ENDING + s[k:]
wr('p7.js', s)
print('patched')

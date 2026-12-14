# v141: themed furniture. Every site gets its own prop list out of the modelled kit (footprints read from the kit modules),
# furniture stands against walls facing the room, loose pieces sit in the open, loot no longer spawns inside furniture. Idempotent.
import os, re, ast
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
KIT = os.path.join(D, '..', 'blender', 'da_scripts')
def rd(n): return open(os.path.join(D, 'src', n), encoding='utf-8').read()
def wr(n, s): open(os.path.join(D, 'src', n), 'w', encoding='utf-8', newline='').write(s)
def rep(s, a, b, tag):
    if b in s: return s
    assert s.count(a) == 1, '%s: anchor found %d times' % (tag, s.count(a))
    return s.replace(a, b)

# footprints straight from the Blender modules, so the colliders always match the models
FOOT = {}
for mod in ('kit_demo', 'kit_props_a', 'kit_props_b', 'kit_props_c'):
    src = open(os.path.join(KIT, mod + '.py'), encoding='utf-8').read()
    m = re.search(r'^FOOT\s*=\s*(\{.*?\n?\})', src, re.S | re.M); assert m, mod
    FOOT.update(ast.literal_eval(m.group(1)))
print(len(FOOT), 'kit footprints:', ' '.join(sorted(FOOT)))

PROPS = {
 'annex': 'desk chair cabinet locker console server_rack lab_bench reception shelf crate',
 'hotel': 'bed sofa reception piano cabinet chair desk cart bench stove',
 'greywater': 'pump valve_manifold tank barrel crate workbench locker console pallet',
 'pinecrest': 'bunk stove bench sofa cot crate shelf workbench chair desk',
 'cinder': 'conveyor forklift workbench pallet crate barrel locker winch fuel_cask tank',
 'funland': 'arcade carousel_horse mascot kiosk turnstile bench mannequin cart crate chair',
 'saltmine': 'minecart winch crate barrel workbench pallet debris bone_pile bunk fuel_cask',
 'verity': 'gurney screen bed lab_bench cabinet cart chair reception specimen_tube locker',
 'site9': 'specimen_tube lab_bench console server_rack cage locker terminal tank gurney crate',
 'bunker': 'bunk gun_rack console locker crate fuel_cask stove cot desk server_rack',
 'school': 'school_desk chalkboard locker piano chair shelf desk cabinet bench school_desk',
 'warehouse': 'forklift pallet crate shelf conveyor workbench barrel locker cart winch',
 'metro': 'turnstile bench kiosk locker crate debris console cart barrel chair',
 'cannery': 'conveyor pump stove tank barrel pallet crate workbench locker valve_manifold',
 'orbital': 'console server_rack specimen_tube bunk locker lab_bench tank crate terminal cabinet',
 'vestry': 'pew altar coffin piano cabinet shelf bench chair pew screen',
 'zoo': 'cage tank bench kiosk crate barrel shelf turnstile lab_bench cage',
 'mall': 'mannequin kiosk sofa bench arcade shelf cart mascot reception turnstile',
 'lighthouse': 'bunk stove winch cot crate barrel desk chair shelf telescope',
 'ferry': 'bunk sofa bench winch cabinet cart crate barrel stove reception',
 'theatre': 'theatre_seats piano mannequin sofa cabinet cart mascot crate screen theatre_seats',
 'studio': 'tv_camera console server_rack sofa desk chair terminal cabinet reception tv_camera',
 'icelab': 'lab_bench specimen_tube bunk server_rack stove locker crate tank console fuel_cask',
 'observatory': 'telescope console desk shelf chalkboard terminal cabinet chair sofa server_rack',
 'prison': 'bunk cell_toilet gun_rack bench locker cabinet chair crate reception cage',
 'oilrig': 'winch pump valve_manifold fuel_cask tank barrel crate locker bunk workbench',
 'reactor': 'console fuel_cask pump valve_manifold server_rack tank terminal locker crate barrel',
 'ossuary': 'coffin bone_pile pew altar debris cabinet crate barrel bench coffin',
 'zero': 'specimen_tube console server_rack cage gurney lab_bench terminal tank locker fuel_cask',
}
OLD = set('crate desk locker shelf bed cart tank cabinet pallet cot mascot generator terminal beacon sample_station corpse debris chair barrel pipe'.split())
for site, lst in PROPS.items():
    for n in lst.split(): assert n in OLD or n in FOOT, '%s: no model for %s' % (site, n)
# pieces that sit in the open instead of against a wall
OPEN = 'crate pallet debris cart tank corpse pipe lab_bench conveyor theatre_seats pew school_desk coffin gurney bone_pile bench turnstile kiosk tv_camera telescope piano fuel_cask specimen_tube cage pump minecart carousel_horse forklift mannequin winch'

s = rd('p2.js')
for site, lst in PROPS.items():
    new = 'props:[' + ','.join("'%s'" % n for n in lst.split()) + ']'
    i = s.index("{id:'%s'," % site); j = s.index('props:[', i); e = s.index(']', j) + 1
    assert j - i < 900, site
    s = s[:j] + new + s[e:]
wr('p2.js', s)

s = rd('p3.js')
foot_js = ','.join('%s:[%s]' % (k, ','.join('%g' % v for v in FOOT[k])) for k in sorted(FOOT))
if 'const PROP_OPEN=' not in s:
    a = 'const PROP_FOOT={'; assert s.count(a) == 1
    s = s.replace(a, "const PROP_OPEN={};'%s'.split(' ').forEach(n=>PROP_OPEN[n]=1);\n" % OPEN + a + foot_js + ',')
old = ("const np=ri(rng,2,Math.min(5,r.w*r.h));const used=[];\n"
       "      for(let i=0;i<np;i++){const pn=pick(loc.props,rng);const px=rr(rng,r.x*CELL+1.2,(r.x+r.w)*CELL-1.2),pz=rr(rng,r.z*CELL+1.2,(r.z+r.h)*CELL-1.2);if(used.some(u=>dist2(u[0],u[1],px,pz)<1.8))continue;used.push([px,pz]);map.props.push({n:pn,x:px,z:pz,k,rot:ri(rng,0,3)*Math.PI/2+rr(rng,-0.2,0.2),id:'p'+map.props.length,room:r.id});}")
new = ("/* furniture: most pieces stand with their backs to a solid wall and face the room; loose things sit in the open, clear of the walls, the doors and the middle */\n"
       "      const np=Math.min(12,2+Math.round(r.w*r.h*rr(rng,0.9,1.3)));const used=[];const slots=[];\n"
       "      for(let cz=r.z;cz<r.z+r.h;cz++)for(let cx=r.x;cx<r.x+r.w;cx++)for(let d=0;d<4;d++){const nx=cx+DIRS[d][0],nz=cz+DIRS[d][1];if(nx>=r.x&&nx<r.x+r.w&&nz>=r.z&&nz<r.z+r.h)continue;\n"
       "        const n=inb(nx,nz)?lay.cells[idx(nx,nz)]:T_VOID;if(!(n===T_VOID||(n!==T_YARD&&n!==T_STAIR&&n!==T_ELEV&&lay.blocked.has(edgeKey(cx,cz,nx,nz)))))continue;\n"
       "        const wx=(cx+0.5+DIRS[d][0]*0.5)*CELL,wz=(cz+0.5+DIRS[d][1]*0.5)*CELL;if(map.windows.some(w=>w.k===k&&Math.abs(w.x-wx)<0.1&&Math.abs(w.z-wz)<0.1))continue;slots.push([wx,wz,-DIRS[d][0],-DIRS[d][1]]);}\n"
       "      for(let i=0;i<np;i++){const pn=pick(loc.props,rng);const f=PROP_FOOT[pn]||[1,1,1];\n"
       "        if(!PROP_OPEN[pn]&&!PHYS_PROPS[pn]&&slots.length){const sl=slots.splice(ri(rng,0,slots.length-1),1)[0];const j=rr(rng,-0.35,0.35),o=0.17+f[1]/2;\n"
       "          map.props.push({n:pn,x:sl[0]+sl[2]*o+(sl[2]?0:j),z:sl[1]+sl[3]*o+(sl[3]?0:j),k,rot:Math.atan2(sl[2],sl[3])+rr(rng,-0.04,0.04),id:'p'+map.props.length,room:r.id});continue;}\n"
       "        const px=rr(rng,r.x*CELL+2.0,(r.x+r.w)*CELL-2.0),pz=rr(rng,r.z*CELL+2.0,(r.z+r.h)*CELL-2.0);if(dist2(px,pz,r.cx,r.cz)<2.3||used.some(u=>dist2(u[0],u[1],px,pz)<2.6))continue;used.push([px,pz]);map.props.push({n:pn,x:px,z:pz,k,rot:ri(rng,0,3)*Math.PI/2+rr(rng,-0.2,0.2),id:'p'+map.props.length,room:r.id});}")
s = rep(s, old, new, 'place')
# loot keeps out of the furniture
old = "const px=rr(rng,r.x*CELL+0.8,(r.x+r.w)*CELL-0.8),pz=rr(rng,r.z*CELL+0.8,(r.z+r.h)*CELL-0.8);map.items.push({tpl:it.tpl,value:it.value,x:px,z:pz,k,id:'i'+map.items.length,room:r.id,rot:rng()*TAU});}"
new = ("let px,pz,tr=0;do{px=rr(rng,r.x*CELL+0.8,(r.x+r.w)*CELL-0.8);pz=rr(rng,r.z*CELL+0.8,(r.z+r.h)*CELL-0.8);}while(++tr<8&&map.props.some(p=>{if(p.k!==k||p.room!==r.id)return false;const f=PROP_FOOT[p.n]||[1,1];return dist2(p.x,p.z,px,pz)<Math.max(f[0],f[1])/2+0.25;}));"
       "map.items.push({tpl:it.tpl,value:it.value,x:px,z:pz,k,id:'i'+map.items.length,room:r.id,rot:rng()*TAU});}")
s = rep(s, old, new, 'loot')
wr('p3.js', s)
print('patched')

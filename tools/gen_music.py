"""Composed music stems via ElevenLabs Music API -> audio/music_*.mp3 (looping beds). Key from ELEVENLABS_API_KEY only."""
import json, os, sys, time, urllib.request, urllib.error
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'audio')
API = 'https://api.elevenlabs.io/v1'
STEMS = [
    ('music_calm',  'Slow, sparse, dread-soaked horror ambient bed. Sub bass drone around 40Hz, distant detuned piano notes every few seconds, faint tape hiss, no melody, no percussion, seamless loop, industrial abandoned facility', 60000),
    ('music_dread', 'Rising tension horror underscore. Low cello swells, dissonant string clusters creeping in, slow heartbeat-like thud every two seconds, metallic scrapes far away, builds but never resolves, seamless loop', 60000),
    ('music_hunt',  'Frantic horror chase music. Pounding irregular drums, screeching strings, distorted bass stabs, sirens buried in the mix, relentless, seamless loop', 45000),
    ('music_collapse', 'Apocalyptic horror climax. Massive brass clusters, sub drops, alarm tones, choir of screams processed into drones, everything is ending, seamless loop', 45000),
]
def main():
    key = os.environ.get('ELEVENLABS_API_KEY', '').strip()
    if not key: print('ELEVENLABS_API_KEY missing'); sys.exit(2)
    only = sys.argv[1].split(',') if len(sys.argv) > 1 else None
    for name, prompt, ms in STEMS:
        if only and name not in only: continue
        path = os.path.join(OUT, name + '.mp3')
        if os.path.exists(path): print('skip', name); continue
        body = json.dumps({'prompt': prompt, 'music_length_ms': ms, 'model_id': 'music_v1'}).encode()
        req = urllib.request.Request(API + '/music?output_format=mp3_44100_128', data=body, headers={'xi-api-key': key, 'Content-Type': 'application/json', 'Accept': 'audio/mpeg'})
        try:
            with urllib.request.urlopen(req, timeout=300) as r: data = r.read()
            open(path, 'wb').write(data); print('ok', name, len(data))
        except urllib.error.HTTPError as e:
            print('HTTP', e.code, name, e.read().decode(errors='ignore')[:300])
            if e.code in (401, 402, 403, 429): break
        time.sleep(1)
    # manifest refresh: add music_* entries as loops
    mp = os.path.join(OUT, 'manifest.json')
    man = json.load(open(mp)) if os.path.exists(mp) else {'clips': {}}
    for f in sorted(os.listdir(OUT)):
        if f.startswith('music_') and f.endswith('.mp3'): man['clips'][f[:-4]] = {'file': 'audio/' + f, 'loop': True}
    json.dump(man, open(mp, 'w'), indent=1); print('manifest', len(man['clips']))
if __name__ == '__main__': main()

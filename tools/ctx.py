# usage: python tools/ctx.py <regex> [before=200] [after=600] [files...]  -> prints windows around each match in src/
import re, sys, glob, os
pat = re.compile(sys.argv[1]); b = int(sys.argv[2]) if len(sys.argv) > 2 else 200; a = int(sys.argv[3]) if len(sys.argv) > 3 else 600
files = sys.argv[4:] or sorted(glob.glob(os.path.join(os.path.dirname(__file__), '..', 'src', 'p*')))
last = (None, -1)
for f in files:
    f = f if os.path.exists(f) else os.path.join(os.path.dirname(__file__), '..', 'src', f)
    s = open(f, encoding='utf-8').read()
    for m in pat.finditer(s):
        if last[0] == f and m.start() < last[1]: continue
        ln = s.count('\n', 0, m.start()) + 1
        sys.stdout.buffer.write(('--- %s:%d\n%s\n' % (os.path.basename(f), ln, s[max(0, m.start() - b):m.end() + a])).encode('utf-8', 'replace')); last = (f, m.end() + a)

"""Fail if any init .rc file has an 'on' section without commands (crashes the Gingerbread init)."""
import sys
bad=0
for p in sys.argv[1:]:
    cur=None;n=0
    for l in open(p,errors='replace').read().splitlines()+['on END']:
        t=l.strip()
        if not t or t.startswith('#'): continue
        w=t.split()[0]
        if w in('on','service') and not l[:1].isspace():
            if cur and n==0: print(p,'EMPTY:',cur); bad+=1
            cur=t if w=='on' else None; n=0
        elif cur: n+=1
print('empty sections:',bad); sys.exit(bad>0)

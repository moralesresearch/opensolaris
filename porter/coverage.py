#!/usr/bin/env python3
"""How many of the Arch packages OpenSun OS uses already exist for illumos?
   coverage.py VOLTOS_CHECKOUT AVAIL.txt [names]"""
import glob, os, re, subprocess, sys
top, avail = sys.argv[1:3]
here = os.path.dirname(os.path.abspath(__file__))
have = {m.group(1) for l in open(avail) if (m := re.match(r'(\S+)-\d[^\s-]*\s', l))}
low = {h.lower(): h for h in have}
pmap = {f[0]: f[1].split() for l in open(here + '/pkgmap.tsv') if l.strip() and l[0] != '#' for f in [l.rstrip('\n').split('\t')]}
ours = {os.path.basename(os.path.dirname(p)) for p in glob.glob(top + '/packages/*/PKGBUILD')}
want = {l.split('#')[0].strip() for l in open(top + '/archiso/packages.x86_64')} - {''}
for p in ours:
    o = subprocess.run(['bash', '-c', '. "$1" >/dev/null 2>&1; echo ${depends[*]} ${makedepends[*]}', 'x', f'{top}/packages/{p}/PKGBUILD'], capture_output=True, text=True).stdout
    want |= {re.split('[<>=]', d)[0] for d in o.split()}
kinds = {}
for w in sorted(want - ours):
    m = pmap.get(w)
    if m and m[0] in ('base', 'linux', 'drop'):
        k = m[0]
    else:
        alts = [m] if m else [[a] for a in (w, w.replace('python-', 'py313-'), re.sub('^python-', 'py312-', w), w.replace('perl-', 'p5-'))]
        k = 'pkgsrc' if any(all(x.lower() in low for x in a) for a in alts) else 'missing'
    kinds.setdefault(k, []).append(w)
print('external packages:', sum(map(len, kinds.values())))
for k, v in kinds.items():
    print(f'  {k:8}{len(v):4}  {" ".join(v) if k in ("missing",) else ""}')
print('our recipes already in pkgsrc:', sorted((p, low[(pmap.get(p) or [p])[0].lower()]) for p in ours if (pmap.get(p) or [p])[0].lower() in low))

import re, os, sys
S=os.path.dirname(os.path.abspath(__file__))+'/'
OUT=sys.argv[1] if len(sys.argv)>1 else '/home/claude/jam-site/index.html'
t=open(S+'src.html').read()
for k in ['gsface','defs','loader','notescss','notesphone','pw','hl','guidedoc']:
    t=t.replace('__'+k.upper()+'__', open(S+f'part-{k}.txt').read())
left=re.findall(r'__(?:GSFACE|DEFS|LOADER|NOTESCSS|NOTESPHONE|PW|HL|GUIDEDOC)__', t)
assert not left, left
open(OUT,'w').write(t)
print('built', len(t))

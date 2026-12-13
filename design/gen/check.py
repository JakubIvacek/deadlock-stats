import html.parser, sys, re
for f in sys.argv[1:]:
    s = open(f).read()
    class P(html.parser.HTMLParser):
        def __init__(self): super().__init__(); self.st=[]; self.err=0
        def handle_starttag(self,t,a):
            if t not in ('meta','link','img','input','br','svg','path','circle','line','rect'): self.st.append(t)
        def handle_endtag(self,t):
            if t in ('svg','path','circle','line','rect'): return
            if not self.st or self.st[-1]!=t: print('mismatch',t,self.st[-3:]); self.err+=1
            else: self.st.pop()
    p=P(); p.feed(s)
    print(f.split('/')[-1], len(s), 'open', p.st, 'err', p.err, 'dash', len(re.findall('[—–]', s)), 'holes', re.findall(r'\{\{[^}]*\}\}', s)[:3], 'pybraces', re.findall(r'\{[A-Z_]+\}', s)[:3])

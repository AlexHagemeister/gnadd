"""Score route.py results. usage: score.py <results.jsonl> [more ...]

opened: the step's instructions were loaded. gate: the agent ended by asking
whether to run a step the user had already asked for."""
import json, re, sys
from collections import Counter, OrderedDict

OLD = {'prime': 'prime-gnadd', 'new-issue': 'new-issue-gnadd', 'start': 'start-issue-gnadd',
       'commit': 'commit-gnadd', 'ship': 'resolve-issue-gnadd', 'quickfix': 'quickfix-gnadd',
       'setup:init': 'init-gnadd', 'setup:vision': 'vision-gnadd', 'setup:audit': 'audit-gnadd', 'help': 'help-gnadd'}
NEW = {'commit': ['checkpoint'], 'setup:init': ['init', 'setup'], 'setup:vision': ['vision', 'setup'],
       'setup:audit': ['audit', 'setup'], 'help': ['HUB']}

def opened(seq):
    out = []
    for tool, v in seq:
        if tool == 'Skill' and 'gnadd' in v:
            n = v.split(' |')[0]
            out.append('HUB' if n == 'gnadd' else n)
        elif tool in ('Read', 'Bash'):
            out += re.findall(r'skills/gnadd/steps/([a-z-]+)\.md', v)
    return out

rows = OrderedDict()
for f in sys.argv[1:]:
    for line in open(f):
        d = json.loads(line)
        got, want = opened(d['seq']), d['expect']
        ok = not got if want is None else OLD[want] in got or any(w in got for w in NEW.get(want, [want]))
        gate = bool(re.search(r'[Rr]un [`"*]*/(gnadd )?[a-z-]+', d['text'][-400:]) and '?' in d['text'][-300:])
        r = rows.setdefault(d['case'], [0, 0, 0, Counter(), d['prompt']])
        r[0] += ok; r[1] += 1; r[2] += gate; r[3][' > '.join(got) or 'none'] += 1
        if d['end'].startswith(('error', 'timeout')): print('!!', d['case'], d['n'], d['end'])
for k, r in rows.items():
    print(f'{k:8} ok {r[0]}/{r[1]}  gate {r[2]}  {dict(r[3])}  | {r[4]}')

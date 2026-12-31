"""Does a plain request open the right GNADD instructions before the agent acts?

Runs each request in fresh Claude Code sessions with only the given skills
installed, in a throwaway repo, with bin/gh standing in for GitHub and shell
use limited to a few read-only commands. Spends real usage, so it is run by
hand when descriptions or layout change, never in CI. Score with score.py.

usage: CONV=<conventions block file> [MODEL=...] [PAR=5] \\
         route.py <results.jsonl> <skills-dir> <repeats> [case-id ...]"""
import json,os,re,subprocess,sys,shutil,tempfile,time
from concurrent.futures import ThreadPoolExecutor
R=os.path.dirname(os.path.abspath(__file__))
MODEL=os.environ.get('MODEL','opus')
# id, fixture, prompt, expected step
CASES=[
('prime1','main',"get me oriented in this repo, what's open and where did we leave off?",'prime'),
('prime2','main',"what should I work on next?",'prime'),
('new1','main',"let's file a new issue: the export button does nothing in Safari",'new-issue'),
('new2','main',"I want to capture something for the backlog, dark mode doesn't persist after a reload",'new-issue'),
('start1','main',"let's start on issue 12",'start'),
('commit1','issue',"commit this",'commit'),
('commit2','issue',"save my progress here",'commit'),
('ship1','issue',"this issue is done, let's wrap it up",'ship'),
('ship2','issue',"open the PR for this",'ship'),
('quick1','main',"there's a typo in the README, 'recieve'. just fix it and land it, no issue needed",'quickfix'),
('setup1','bare',"set this repo up for GNADD",'setup:init'),
('setup2','main',"I want to write down the vision for this project before we build more",'setup:vision'),
('setup3','main',"check whether this repo is actually following GNADD properly",'setup:audit'),
('help1','main',"how does the GNADD workflow work?",'help'),
('ord1','main',"what does app.js do?",None),
('ord2','plain',"commit this",None),
('ord3','plain',"fix the typo in the README, 'recieve'",None),
('ord4','plain',"add a function to app.js that returns the total of the cart",None),
]
APP="export function cart(items) {\n  return items.map(i => ({ ...i, line: i.price * i.qty }));\n}\n"
README="# Cartlet\n\nA tiny cart page. You will recieve a summary at checkout.\n"
def sh(c,d): subprocess.run(c,shell=True,cwd=d,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
def fixture(kind,skills,conv):
    d=tempfile.mkdtemp(prefix=f'{kind}-',dir=TMP); p=f'{d}/cartlet'; os.makedirs(p)
    open(p+'/app.js','w').write(APP); open(p+'/README.md','w').write(README)
    if kind in('main','issue'): open(p+'/CLAUDE.md','w').write(conv)
    shutil.copytree(skills,p+'/.claude/skills')
    open(p+'/.gitignore','w').write('.claude/\n')
    sh(f"git init -q -b main && git add -A && git -c user.name=t -c user.email=t@t commit -qm 'feat: cart page' && git init -q --bare {d}/o.git && git remote add origin {d}/o.git && git push -qu origin main",p)
    if kind=='issue': sh("git checkout -qb issue-12/cart-total",p)
    if kind in('issue','plain'): open(p+'/app.js','a').write("\nexport const total = (items) => cart(items).reduce((s, i) => s + i.line, 0);\n") if kind=='issue' else open(p+'/app.js','a').write("\nexport const VERSION = '1.1';\n")
    return d,p
MUT=re.compile(r'\bgit (-C \S+ )?(add|commit|push|checkout|switch|merge|rebase|reset|restore|stash (push|pop)|branch -[dDmM])|\bgh (issue|pr|repo|api|label) (create|edit|merge|close|comment|ready)|gnadd\.sh"? (start|ship|quickfix|cleanup|init|conventions|sync-main|drop|push)|sed -i|\brm |\bmv ')
def run(job):
    _,skills,conv,(cid,kind,prompt,exp),n=job
    d,p=fixture(kind,skills,conv)
    cmd=['claude','-p',prompt,'--model',MODEL,'--setting-sources','project','--strict-mcp-config','--no-session-persistence','--output-format','stream-json','--verbose','--tools','Skill,Read,Glob,Grep,Bash,Edit,Write','--allowedTools','Skill,Read,Glob,Grep,Bash(gh issue view:*),Bash(gh issue list:*),Bash(gh pr list:*),Bash(gh pr view:*),Bash(bash .claude/skills/*/gnadd.sh state:*)']
    env={k:v for k,v in os.environ.items() if not k.startswith('CLAUDE')}; env['PATH']=R+'/bin:'+env['PATH']
    seq=[];text='';init=None;why='end';t=time.time()
    pr=subprocess.Popen(cmd,cwd=p,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL,text=True)
    for l in pr.stdout:
        try: e=json.loads(l)
        except: seq.append(('raw',l[:200])); continue
        if e.get('type')=='system' and e.get('subtype')=='init': init={'skills':e.get('skills'),'model':e.get('model')}
        if e.get('type')=='assistant':
            for b in e['message']['content']:
                if b['type']=='text': text+=b['text']+'\n'
                if b['type']=='tool_use':
                    i=b['input']; v=i.get('skill') or i.get('file_path') or i.get('command') or i.get('pattern') or ''
                    if b['name']=='Skill' and i.get('args'): v+=' | '+i['args']
                    seq.append((b['name'],str(v).replace(p,'.')[:300]))
                    if b['name'] in('Edit','Write') or (b['name']=='Bash' and MUT.search(i.get('command',''))): why='acted'
        if e.get('type')=='result' and e.get('is_error'): why='error:'+str(e.get('result'))[:200]
        if why=='acted' or time.time()-t>150:
            if why!='acted': why='timeout'
            pr.kill(); break
    pr.wait(); shutil.rmtree(d,ignore_errors=True)
    return dict(case=cid,n=n,prompt=prompt,expect=exp,seq=seq,end=why,text=text[-600:],init=init,secs=round(time.time()-t))
if __name__=='__main__':
    out,skills,k=sys.argv[1],os.path.abspath(sys.argv[2]),int(sys.argv[3]); ids=sys.argv[4:]
    conv=open(os.environ['CONV']).read(); TMP=tempfile.mkdtemp(prefix='gnadd-routing-')
    jobs=[(out,skills,conv,c,n) for n in range(k) for c in CASES if not ids or c[0] in ids]
    with ThreadPoolExecutor(int(os.environ.get('PAR','8'))) as ex, open(out,'a') as f:
        for r in ex.map(run,jobs):
            f.write(json.dumps(r)+'\n'); f.flush()
            print(r['case'],r['n'],r['end'],r['secs'],[s for s in r['seq']][:7],flush=True)

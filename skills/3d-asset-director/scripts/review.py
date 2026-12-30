"""Prepare a blind review packet. Bind findings to exact evidence and retest changed builds."""
from pathlib import Path
import argparse,hashlib,json,shutil,re
from inspect_rigid import check


def fingerprint(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def packet(folder,brief,views):
    folder.mkdir(parents=True,exist_ok=False)
    shutil.copyfile(brief,folder/'brief.txt')
    files = ['brief.txt']
    keys = []
    for key,source in views:
        check(re.fullmatch('[A-Za-z0-9_-]+',key) and key not in keys,'invalid view')
        keys.append(key)
        for name in ('reference.png','candidate.png','difference.png','metrics.json'):
            path = key+'-'+name
            shutil.copyfile(Path(source)/name,folder/path)
            files.append(path)
    evidence = {k:fingerprint(folder/k) for k in files}
    (folder/'manifest.json').write_text(json.dumps(dict(views=keys,files=evidence),indent=2))
    print(fingerprint(folder/'manifest.json'))


def verify(folder,critique,previous=None):
    index = folder/'manifest.json'
    report = json.loads(critique.read_text())
    digest = fingerprint(index)
    check(report['packet']==digest,"stale critique")
    manifest = json.loads(index.read_text())
    for name,value in manifest['files'].items():
        check(Path(name).name==name and fingerprint(folder/name)==value,'changed evidence '+name)
    check(report['mode'] in ('independent','self-review'),'identify review mode')
    check(set(report['inspected'])==set(manifest['views']),'uninspected views')
    check(report['decision'] in ('accept','revise','blocked'),'decision')
    issues = report['findings']
    check(type(issues)==list and len(issues)<=5,'limit to five findings')
    for issue in issues:
        check(issue['view'] in manifest['views'] and issue['severity'] in ('blocker','major','minor'),
              'invalid finding')
        for k in ['location','evidence','fix','retest']:
            check(isinstance(issue[k],str) and issue[k].strip(),'missing '+k)
    if previous:
        old = json.loads(previous.read_text())
        check(old['packet']!=digest,'unchanged evidence')
        check(set(old['inspected'])<=set(report['inspected']),'prior view dropped')
        check(len(report['retests'])==len(old['findings']),'missing retest results')
        check(all(isinstance(x,str) and x.strip() for x in report['retests']),'empty retest')
    failed = [v for v in manifest['views'] if
              json.loads((folder/(v+'-metrics.json')).read_text())['passed'] is not True]
    ok = report['decision']=='accept' and not failed and all(i['severity']=='minor' for i in issues)
    return dict(passed=ok,review=report['mode'],independence_verified=False,
                failed_metrics=failed,findings=len(issues))


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='cmd',required=True)
    pack = commands.add_parser('pack')
    pack.add_argument('out',type=Path)
    pack.add_argument('brief',type=Path)
    pack.add_argument('--view',action='append',nargs=2,required=True,metavar=('NAME','COMPARISON'))
    judge = commands.add_parser('check')
    judge.add_argument('folder',type=Path)
    judge.add_argument('critique',type=Path)
    judge.add_argument('--previous',type=Path)
    a = parser.parse_args()
    if a.cmd=='pack':
        packet(a.out,a.brief,a.view)
    else:
        result = verify(a.folder,a.critique,a.previous)
        print(json.dumps(result))
        raise SystemExit(0 if result['passed'] else 1)

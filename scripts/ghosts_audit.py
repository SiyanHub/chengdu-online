"""Freeze the fit rule, then audit a geographically held-out fold once.

Only small aggregate reports and a handful of proposals belong outside
checks/ghosts/local. No source data or building list is published here.
"""
from collections import Counter
import argparse,hashlib,json
from pathlib import Path
from ghosts_scan import (OUT,tiles,np,save_report,load_report,SOLID,zipfile,
                        seam_manifest)
from ghosts_controls import support
from ghosts_match import inspect,Neighbours
from ghosts_stress import historical,clones

def version():
 digest=hashlib.sha256()
 for m in ('scan','controls','match','stress'):
  p=Path(__file__).with_name('ghosts_'+m+'.py')
  digest.update(p.read_text(encoding='utf8').encode('utf8'))
 return digest.hexdigest()

def summarise(k,a,b,q,proof):
 def describe(o):
  return dict(id=o['id'],kind=o['kind'],code=o['code'],h=o['h'],
      size=round(o['area'],2),roof=o['sem'][0],near=max(o['sem'][:6]),
      probes=max(o['sem'][:10]),road=o['sem'][11],old=o['prior'],
      independent=round(o['cm'][0],4),residential=round(o['cm'][3],4))
 return dict(key=k,source=describe(a),target=describe(b),centred=round(q,4),
          distance=round(float(np.linalg.norm(np.subtract(a['xy'],b['xy']))),2),
          **proof)

def evaluate(which):
 metrics=Counter();silver=Counter();synthetic=Counter();proposals=[]
 coverage=load_report('census.json')['coverage']
 # These summary counts are not fitted thresholds.
 rows=[r for r in coverage if (r['fold']==0)==(which=='test')]
 for T in tiles(which):
  for a,b,q,reason,proof in inspect(T):
   metrics[reason or 'proposed']+=1
   if not reason:proposals.append(summarise(T['key'],a,b,q,proof))
  silver.update(historical(T,Neighbours(support(T))))
  synthetic.update(clones(T))
 assert sum(metrics.values())==sum(r.get('shapePairs',0)for r in rows)
 assert not silver['standingAccepted']
 assert not synthetic['wrong']and not synthetic['aliasAccepted']
 report=dict(tiles=len(rows),workingSets=sum('shapePairs'in r for r in rows),
   eligibleEvidence=sum(r['support']for r in rows),
   shapePairs=sum(metrics.values()),firstDecision=dict(metrics),
   previousAndStanding=dict(silver),stress=dict(synthetic))
 return report,proposals

def unique_proposals(records):
 # An ambiguous destination, repeated ID or conflicting legacy claim is a
 # veto, not an opportunity to pick the better looking of two matches.
 sources=Counter(p['source']['id']for p in records)
 targets=Counter(p['target']['id']for p in records)
 matches=[]
 old={i for row in seam_manifest()['tiles'].values()for i in row}
 with zipfile.ZipFile(SOLID)as z:
  for p in records:
   a,b=p['source']['id'],p['target']['id']
   if sources[a]!=1 or targets[b]!=1 or b in sources or a in old:continue
   names=Counter(r[1]for r in json.loads(z.read('solid/'+p['key']+'.json')))
   if names[a]!=1 or names[b]!=1:continue
   p['supportInPriorReview']=sum(c in old for c,d in p['refs'])
   matches.append(p)
 return sorted(matches,key=lambda p:(p['key'],p['source']['id']))

def main():
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('--freeze',action='store_true',help='Record the training-rule checksum before testing.')
 args=parser.parse_args()
 ref=OUT/'frozen.json'
 if args.freeze and not ref.exists():
  save_report('frozen.json',dict(sha256=version(),holdout='(x + 2*y) modulo 5 equals 0'))
 assert ref.exists(),'Use --freeze after training'
 frozen=load_report('frozen.json')
 assert frozen['sha256']==version(),'Different rule. The same test split is no longer blind.'
 result=dict(**frozen,summary=load_report('census.json')['summary'])
 proposals=[]
 for partition in ('train','test'):
  report,sample=evaluate(partition)
  result[partition]=report
  print(partition,report,flush=True)
  proposals.extend(sample)
 selected=unique_proposals(proposals)
 result.update(unique=len(selected),conflicts=len(proposals)-len(selected),
   basis=dict(Counter(r['mode']for r in selected)),
   proposedArea=round(sum(r['source']['size']for r in selected),2))
 save_report('report.json',result)
 save_report('selected.json',selected)
 print('Preview',result['unique'],result['basis'],result['proposedArea'])
if __name__=='__main__':main()

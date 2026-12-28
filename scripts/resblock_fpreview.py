"""Run the Pidu comparisons against an unmodified preview server.

If the location hasn't been registered yet the launcher adds the reference
in memory in this process only. --baseline removes it for the captures.
"""
import os,json,subprocess,sys
from resblock_fsource import *
from resblock_preview import SCRIPT
VIEWS_F={
 'f-courts':[-16612,15440,396,-31,42,34,0,False,48],
 'f-23':[-16777.32,15493.01,153,-39,21,47,0,False,51],
 'f-villas':[-16645,15480,105,-9,28,15,0,False,53],
 'f-end':[-16489.07,15390.36,146,-49,37,17,0,False,54],
 'f-loggia':[-16638,15500,24,-116,2,12.8,0,False,56],
 'f-porch':[-16645.531,15504.748,121.02,9,.12,69],
 'f-row':[-16586.79,15439.75,124.47,11,.12,70],
 'f-corner':[-16424.31,15376.64,123.45,12,.12,70],
 'f-23-porch':[-16788.973,15470.507,32.34,11,.12,69],
 'f-arcade':[-16492.17,15275.81,21.2,-42,16,2.56,0,False,44],
 'f-tea':[-16498.911,15265.546,33.3,4.5,.12,63],
 'f-seat':[-16496.419,15275.84,33.3,-12,.12,66],
 'f-tea-night':[-16498.911,15265.546,33.3,4.5,.12,63],
 'f-night':[-16612,15440,361,-51,32,46,0,False,53],
 'f-porch-night':[-16644.21,15503.95,121.02,9,.12,69],
}
def preview_f(args):
 before='--baseline'in args
 keys=[s for s in args if s!='--baseline']
 script=SCRIPT.replace('viewer24.json','viewerF.json')
 if before:
  script=script[:script.index('  const state=')]+script[script.index('  await page.screenshot'):]
  script=script.replace('for(const ref of refs)',r"""for(const ref of refs)contents=contents.replace(/^\s*\[\s*['"]resblockflamenco['"].*$/gm,'')
     for(const ref of [])""")
  script=script.replace("path:'checks/resblock/'","path:'checks/resblock/old-'")
  script=script.replace('  await page.screenshot',"""  if(await page.evaluate(()=>cityQA.tiles.places.groups.get('resblockflamenco')?.visible))
     throw Error('Pidu overlay active during baseline')
  await page.screenshot""")
 env={**os.environ,'SKY_REFS':json.dumps([REF_F]),
      'SKY_CAMERAS':json.dumps([[s,TWO,VIEWS_F[s]]for s in keys or VIEWS_F])}
 if before:env.pop('PUBLIC_BUILD',None)
 if not keys and not before:env['SKY_SAVE']='1'
 subprocess.run(['node','--input-type=module','-'],input=script,encoding='utf8',env=env,check=True)
if __name__=='__main__':preview_f(sys.argv[1:])

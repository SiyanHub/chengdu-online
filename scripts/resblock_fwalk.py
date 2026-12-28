"""Cross three original blocking polygons along the mapped footways.

Playwright sends actual Shift+W for every leg. Pass/fail uses the solved
feet, not a camera animation or a teleport past the original obstruction.
"""
import os,subprocess
from resblock_fdetails import *
from resblock_preview import SCRIPT

def routes():
 out=[]
 for tail,index,start,size,ghosts in [
  ('44',1,56.,12.5,['c3895643']),('44',2,0.,18.,['c3895643','c3895615']),
  ('49',4,0.,36.,['c3895772']),('50',0,0.,20.,['c3895772'])]:
  key='w13118092'+tail
  pts=LANES[key].coords
  edge=LineString([pts[index],pts[index+1]])
  segment=LineString([edge.interpolate(start),edge.interpolate(start+size)])
  assert segment.distance(TREES)>1. and segment.distance(STATIC)>4.
  cut={i:round(segment.intersection(CANDIDATE[i]).length,3)for i in ghosts}
  assert all(d>2 for d in cut.values())
  a,b=segment.coords
  dx,dy=np.subtract(b,a)/size
  out.append(dict(path=key,part=index,originalBlock_m=cut,direction=[dx,dy],
    pose=[*a,math.degrees(math.atan2(dx,dy))%360,3.5,.12,71],length=size))
 return out
WALK=r"""
 for(const r of tests){
  await page.evaluate(pose=>{
   const f=cityQA.foot
   if(f.active)f.stop(false)
   f.start(pose)
  },r.pose)
  await page.waitForFunction(()=>cityQA.foot.active&&!cityQA.foot.pending&&cityQA.tiles.places.groups.get('resblockflamenco')?.visible,null,{timeout:65000})
  await ready(page,285)
  const start=await page.evaluate(()=>cityQA.foot.coords)
  if(Math.hypot(start[0]-r.pose[0],start[1]-r.pose[1])>.06)throw Error('Moved start')
  let stopped=false
  try{
   await page.keyboard.down('Shift')
   await page.keyboard.down('w')
   await page.waitForFunction(({pose,direction,length})=>{
    const [x,y]=cityQA.foot.coords
    return (x-pose[0])*direction[0]+(y-pose[1])*direction[1]>length-.19
   },r,{timeout:33000})
  }catch{stopped=true}
  finally{await page.keyboard.up('w');await page.keyboard.up('Shift')}
  const state=await page.evaluate(()=>({end:cityQA.foot.coords,errors:cityQA.report.errors}))
  const dx=state.end[0]-start[0],dy=state.end[1]-start[1]
  const cross=Math.abs(dx*r.direction[1]-dy*r.direction[0])
  const along=dx*r.direction[0]+dy*r.direction[1]
  const passed=!stopped&&cross<.372&&Math.abs(along-r.length)<1.05&&!state.errors.length
  console.log(r.path,r.part,passed,'along',along,'lateral',cross)
  result[r.path+'-'+r.part]={...r,start,...state,cross,along,passed}
 }
 fs.writeFileSync('checks/resblock/f-walk.json',JSON.stringify(result,null,2))
 if(page.errors.length||!Object.values(result).every(r=>r.passed))throw Error('Walking regression')
}finally{await browser.close()}
"""
def walk():
 env={**os.environ,'SKY_CAMERAS':json.dumps(routes()),'SKY_REFS':json.dumps([REF_F]),
      'W':'880','H':'510'}
 script=SCRIPT[:SCRIPT.index(" let prev='day'")]+WALK
 subprocess.run(['node','--input-type=module','-'],input=script,encoding='utf8',env=env,check=True)
if __name__=='__main__':walk()

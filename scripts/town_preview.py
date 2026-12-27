"""Exercise the local viewer with the optional Luodai asset, without editing the build."""
from town_base import *
from kuan_preview import PREVIEW as LOCAL_TEST
import subprocess,os,sys,json
def walk(x,y,heading=190.,tilt=5.,fov=69.,h=.221):
 e,n=en(x,y)
 return [round(e,3),round(n,3),heading,tilt,h,fov]
VIEWS={
 'tea-seat':walk(-61.536,-13.843,188.26,-12.,74,.39),
 'balcony':walk(-4.753,-38.109,65.,-13.2,74.,4.42),
 'arch':walk(4.944,-18.507,194.557,5.1,69.),
 'frontage':walk(-52.494,-10.832,264.2,4.,68.),
 'home':walk(3.8393,-18.2554,190.,8.5,70,.56),
 'court':walk(2.435,-27.753,188.7,10.2,73),
 'loft':walk(-3.413,-30.23,176.,13.58,69),
 'entry':walk(386.822,-12.167,284.8,14.,68,.11),
 'street':walk(12.677,-19.633,264.,5.7,63),
 'shops':walk(-87.118,-4.96,97.6,4.58,68),
 'diner':walk(-63.37,-8.339,188.27,6.42,66,.32),
 'tea':walk(-64.155,-12.588,187.76,1.71,74),
 'upper':walk(166.421,-56.284,61.4,7.29,67),
 'guangdong':walk(219.61,-27.987,169.73,17.1,69,.19),
 'theatre':walk(229.71,-85.311,169.71,11.52,70),
 'jiangxi':walk(-124.061,8.137,210.72,8.42,70),
 'stage':walk(-132.975,-7.671,210.71,14.,74),
 'square':walk(80.948,-191.698,181.,10.17,72),
 'museum':walk(82.579,-216.152,192.1,7.9,66),
 'gallery':walk(79.404,-231.553,155.7,22.,80,.45),
 'lanterns':walk(85.136,-236.347,104.2,23.6,77),
 'aerial':[25166,-2200,616,-17,51,15,0,False,58],
 'birds':[25333,-2344,428,-21,57,6,0,False,49],
}
PREVIEW=LOCAL_TEST.replace('kuanzhai','town').replace('Kuanzhai','Luodai').replace('宽窄巷子','洛带古镇').replace('-1172,703,975','25167,-2206,1470').replace('KUAN_','TOWN_').replace("key==='east'","key==='home'")
PREVIEW=PREVIEW.replace('const first=test[0][1]',"""if(process.env.TOWN_STAGE)await page.route('**/city/v2/places/town.glb*',r=>r.fulfill({contentType:'model/gltf-binary',body:fs.readFileSync('checks/town/first.glb')}))
 const first=test[0][1]""")
PREVIEW=PREVIEW.replace("if(key==='home'&&process.env.TOWN_WALK==='1')","if(process.env.TOWN_WALK==='1'&&tracks[key])")
PREVIEW=PREVIEW.replace("},JSON.parse(process.env.TOWN_TRACK))","},tracks[key])")
PREVIEW=PREVIEW.replace("fs.writeFileSync('checks/town/controller.json',JSON.stringify(trail,null,2))","trails[key]=trail")
PREVIEW=PREVIEW.replace("const first=test[0][1]","const tracks=JSON.parse(process.env.TOWN_TRACK||'{}'),trails={}\n const first=test[0][1]")
PREVIEW=PREVIEW.replace("if(page.errors.length)process.exitCode=2", """if(Object.keys(trails).length)fs.writeFileSync('checks/town/controller.json',JSON.stringify(trails,null,2))
 if(page.errors.length)process.exitCode=2""")
def run(keys):
 keys=keys or (['home','guangdong','jiangxi','square','entry']if os.environ.get('TOWN_WALK')=='1'else['home','street','gallery'])
 routes=read(HERE/'model.json')['paths']
 outward=[*routes[home(405)+'-court'][:3],*routes['loft']]
 cafe=routes[REST+'-shop']
 trip=[*outward,*outward[-2::-1],*cafe,*cafe[-2::-1]]
 def both(pts):return [*pts,*pts[-2::-1]]
 gd=[*routes['guangdong'][1:],*routes['guangdong-stage']]
 museum=routes['museum']
 main=[*list(W[UPPER].coords)[::-1],*list(W[LOWER].coords)[-2::-1]]
 # Connect the three museum circuits by the same entry portals.
 inside=routes['inner-pavilion']
 ring=routes['ring']
 visit=[*museum[2:],*ring[:42],*both(inside),*ring[41:],*museum[-1:-3:-1],*routes['gallery'],*museum[-2:1:-1]]
 tracks={'home':trip,'guangdong':both(gd),'jiangxi':both(routes['jiangxi']),'entry':main,'square':visit}
 env={**os.environ,'TOWN_CAMERAS':json.dumps([[key,VIEWS[key]]for key in keys]),
      'TOWN_TRACK':json.dumps({k:[[round(v,4)for v in en(x,y)]for x,y in path]for k,path in tracks.items()if k in keys})}
 task=subprocess.run(['node','--input-type=module','-'],input=PREVIEW,encoding='utf-8',env=env)
 if task.returncode:raise SystemExit(task.returncode)
if __name__=='__main__':run(sys.argv[1:])

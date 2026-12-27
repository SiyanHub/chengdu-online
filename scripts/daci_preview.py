"""Local render checks for the Daci place layer. No changes to the browser bundle."""
from daci_base import *
from kuan_preview import PREVIEW as LOCAL_TEST
import subprocess,os,sys,json
def walk(x,y,heading=27.4,tilt=7.,fov=68,h=.183):
 e,n=en(x,y)
 return [round(e,3),round(n,3),heading,tilt,h,fov]
VIEWS={
 'gate':walk(-1.31,-49.421,27.4,8.,69),
 'maitreya':walk(-1.164,-37.87,27.4,10.,67),
 'garden':walk(-.278,9.777,27.4,6.48,69),
 'hall':walk(-2.656,57.826,31.7,10.85,69),
 'gallery':walk(-15.278,83.342,35.7,10.,68),
 'library':walk(1.744,105.833,27.4,12.87,75),
 'cafe':walk(35.039,40.776,27.4,1.136,66),
 'arch':walk(-10.969,-45.131,61.78,6.77,69),
 'pond':walk(-4.894,-81.28,27.4,6.,67),
 'screen':walk(-.934,-40.13,207.4,8.,66),
 'side':walk(61.3,41.25,28.7,5.69,67),
 'west':walk(-53.841,-37.634,23.7,5.63,68),
 'north':walk(-10.416,172.942,205.4,3.,66),
 'east':walk(89.91,-121.54,31.71,8.,68),
 'mall':walk(2.891,-159.68,27.4,7.,67),
 'apple':walk(109.871,-129.532,207.4,8.,67),
 'inside':walk(109.893,-154.36,207.4,3.,72),
 'ziku':walk(.734,-79.235,132.6,13.773,65),
 'gatepost':walk(-1.1,-90.239,21.74,6.,68),
 'pondwalk':walk(-19.424,-78.41,62.327,7.258,65),
 'northgate':walk(-23.76,168.52,202.4,9.883,68),
 'mansion':walk(114.4,-76.724,30.4,7.536,68),
 'south':walk(-47.652,-157.216,110.04,8.,66),
 'retail':walk(4.792,-192.669,28.3,7.,69),
 'aerial':[1726,-424,401,-38,52,3,0,False,54],
 'roof':[1725,-343,168,-27.4,41,2,0,False,55],
}
from daci_trails import TOUR
PREVIEW=LOCAL_TEST.replace('kuanzhai','daci').replace('宽窄巷子','大慈寺').replace('-1172,703,975','1720,-429,1170').replace('KUAN_','DACI_').replace("key==='east'","key==='gate'")
PREVIEW=PREVIEW.replace('const first=test[0][1]',"""if(process.env.DACI_STAGE)await page.route('**/city/v2/places/daci.glb*',r=>r.fulfill({contentType:'model/gltf-binary',body:fs.readFileSync('checks/daci/first.glb')}))
 const first=test[0][1]""")
def run(keys):
 keys=keys or ['gate','hall','mall']
 env={**os.environ,'DACI_CAMERAS':json.dumps([[key,VIEWS[key]]for key in keys]),
      'DACI_TRACK':json.dumps([[round(v,4)for v in en(x,y)]for x,y in TOUR])}
 subprocess.run(['node','--input-type=module','-'],input=PREVIEW,encoding='utf-8',env=env,check=True)
if __name__=='__main__':run(sys.argv[1:])

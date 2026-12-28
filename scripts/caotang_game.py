"""A walk from Qinghua Road to the study.

All points use the city coordinate convention [east, north, elevation].
The poetry is public domain. This route places verses by association,
not as claims about the exact places at which the poems were written.
"""
from caotang_yard import HOUSE,PINES,FLOOR,GATE_HOUSE
from caotang_pavilion import *

def path_point(x,y):
    return x,y,grade(x,y)+.034

def deck(link,t):
    a,b,_=link
    x,y=lerp(a,b,t)
    z=grade(*a)*(1-t)+grade(*b)*t+.025
    z+=(.139 if link==B3 else .403)*sin(pi*t)**1.41
    return x,y,z

def portal(k,v,h):
    return frame(k)(0,v,LEVELS[k]+h)

def waypoints():
    entry=(11.66,-98.5,ground(11.66,-98.5)+.085)
    stops=[];paths=[]
    def token(key,label,title,verse,point,route):
        origin=stops[-1]['stand'] if stops else world(*entry)
        path=[origin]+[world(*(path_point(*p) if len(p)==2 else p)) for p in route]
        stand=path[-1]
        target=world(*point)
        dx,dn,dz=np.subtract(target,stand)
        yaw=degrees(atan2(dx,dn))%360.
        tilt=degrees(atan2(dz-1.64,hypot(dx,dn)))
        stops.append(dict(id=key,name=label,title=title,verse=verse,point=target,stand=stand,
                          yaw=round(yaw,3),tilt=round(tilt,3)))
        paths.append(path)
    token('gate','草堂正门','怀锦水居止二首·其二','万里桥西宅，百花潭北庄。',
          portal(FRONT,-2.936,3.662),
          [(6.247,-92.657),(1.349,-87.657),(-1.53,-86.33)])
    token('stream','石桥','江村','自去自来堂上燕，相亲相近水中鸥。',
          (-.363,-51.591,.958),
          [(-2.53,-81.64),(-2.32,-79.84,LEVELS[FRONT]),
           (-2.56,-73.18),deck(B1,0.),deck(B1,.49)])
    token('hall','诗史堂','春夜喜雨','好雨知时节，当春乃发生。',
          portal(SHI,-frame(SHI).d*.5+.526,4.361),
          [deck(B1,1.),(-1.591,-40.74),(.1,-37.64),(3.798,-36.318),
           (3.945,-34.381,LEVELS[DAXIE]),(3.739,-32.15,LEVELS[DAXIE]),
           (3.213,-28.696,LEVELS[DAXIE]),(2.018,-26.34),(-.927,-22.29),(-.894,-11.432)])
    token('brush','柴门','客至','花径不曾缘客扫，蓬门今始为君开。',
          portal(CHAI,-1.443,2.956),
          [(-.894,-8.38),(1.616,-4.667),(1.608,.32,LEVELS[SHI]),(1.624,4.184),
           (-.641,7.86),deck(B2,.0),deck(B2,.5),deck(B2,1.)])
    token('shrine','工部祠','绝句二首·其二','江碧鸟逾白，山青花欲燃。',
          portal(GONG,1.717,3.014),
          [(-.561,28.78,LEVELS[CHAI]),(-.519,31.443),(-.811,41.21),(-1.636,48.633,LEVELS[GONG])])
    token('stone','少陵草堂碑亭','绝句二首·其一','迟日江山丽，春风花草香。',
          SHAOLING(0,-.181,STELE_Z+1.228),
          [(-.811,41.21),(7.3,44.1),(13.7,48.),(21.741,52.925,.449)])
    x,y=HOUSE.xy(*PINES[0][:2])
    token('pine','茅屋四松','四松','四松初移时，大抵三尺强。',
          (x,y,grade(x,y)+1.978),
          [deck(B3,0.),deck(B3,.5),deck(B3,1.),(13.92,74.433),GATE_HOUSE,(11.955,82.52)])
    token('desk','茅屋书案','茅屋为秋风所破歌','安得广厦千万间，大庇天下寒士俱欢颜！',
          HOUSE(-2.739,1.501,FLOOR+.863),
          [(16.524,86.94),(18.391,90.843),(18.762,93.26),(18.296,95.664,FLOOR+.013),
           HOUSE(0,-.705,FLOOR+.013),HOUSE(-2.651,-.712,FLOOR+.013)])
    return dict(entry=world(*entry),stops=stops,paths=paths)

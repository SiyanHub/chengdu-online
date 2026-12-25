"""Station throat. Keep the existing survey polylines and their rendered rails.

The three EMUs are independent, parked display meshes. Their centres and
heights follow sampled OSM rail geometry and the same DEM as transport.py.
"""
from east_station import station, STEEL, LIGHT, CAP, WARM, TINT, strip
from placekit import BLANK, METAL, GLASS, LED, STONE, bulb, np


# Only unnamed CBMF public fragments in the rail clearance, checked against
# triangle footprints. audit_conflicts() reproduces this list where the
# intermediate traffic cache is available. Never auto-hide new IDs.
CONFLICTS = [
    505278,505300,505355,1637112,1637204,1637229,1637246,1637262,1637296,
    1637370,1637371,1637384,1637431,1637433,1637649,1637684,1637912,
    1637961,1637963,1638024,1638077,1638096,1638105,1638121,1638131,
    1638151,1638251,1638273,1638380,1640200,1640229,1640268,1640278,
    1640299,1640309,1640328,1640335,1640403,1640410,1640418,1640504,
    1640565,1640571,1640597,1640616,1640691,1640701,1640932,1640971,
    1727531,1727534,1727540,1727543,1727547,1727549,1727555,1727557,
    1727560,1727563,1727564,1727570,1727571,1727574,1727584,1727765,
    1727770,1727778,1727792,1727794,1727799,1727807
]

# Local x for each 10 m of longitudinal travel beginning at |y|=125 m.
ROUTES = {
    5: ('w680645058',1,[-70.72,-70.76,-70.81,-70.86,-70.9,-70.95,-70.99,-71.04,-71.09,
                        -71.13,-71.18,-71.22,-71.14,-70.98,-70.82,-70.67,-70.57,-70.53,
                        -70.5,-70.46,-70.43,-70.35]),
    15:('w503095773',-1,[36.09,36.09,36.09,36.08,36.08,36.08,36.07,36.07,36.06,
                         36.06,36.06,36.06,36.05,36.05,36.05,36.05,36.04,36.04,
                         36.04,36.03,35.96,35.89]),
    21:('w666854782',1,[101.83,101.85,101.87,101.89,101.91,101.92,101.94,101.96,101.98,
                        102.,102.02,102.04,101.92,101.6,101.28,100.81,100.32,99.68,
                        98.94,98.09,97.15,96.21])
}

# Sample rows at aligned portal stations. Across a turnout, keep the through
# wire continuous. At the southern merge two paths share the final hanger.
WIRE_POSITIONS = {
    -239: [-113.1,-108.1,-90.7,-85.3,-69.,-64.1,-47.8,-42.3,-27.5,-22.1,-6.4,-.1,15.3,20.8,36.1,41.9,57.9,64.2,79.9,85.8,101.1,107.8,121.8,128.6,143.1,150.4],
    -294: [-111.3,-106.6,-91.,-85.4,-70.,-64.6,-50.4,-42.8,-27.9,-21.2,-6.,.5,16.,20.6,36.,42.1,57.7,63.9,79.5,85.,100.,106.8,119.6,126.6,139.9,146.8],
    -349: [-107.6,-103.7,-91.4,-85.5,-72.9,-67.8,-55.8,-43.7,-32.5,-16.7,-2.8,2.,18.8,21.,35.8,42.1,57.5,63.7,78.9,84.4,96.6,103.2,114.1,121.3,133.3,139.5],
    -407: [-102.7,-101.3,-92.1,-86.1,-76.5,-72.8,-64.3,-50.5,-43.,-8.9,1.9,3.,21.7,21.7,35.3,42.,56.3,62.3,75.1,81.2,89.4,96.3,103.5,113.2,122.4,129.1],
    239: [-112.7,-106.3,-90.6,-84.5,-71.2,-65.3,-47.5,-41.9,-27.9,-21.7,-5.7,.3,14.8,22.,36.2,44.3,58.3,64.3,80.6,87.5,102.,108.1,123.2,130.6,144.4,151.5],
    294: [-111.2,-105.,-90.,-83.9,-70.5,-63.4,-47.7,-41.5,-28.1,-19.5,-4.5,1.7,14.7,21.4,36.4,43.3,58.7,64.3,80.9,86.4,99.8,105.3,121.1,128.7,141.7,148.4],
    349: [-108.,-102.1,-87.4,-81.6,-70.2,-61.3,-47.8,-38.1,-29.,-13.6,-.8,3.8,16.3,21.6,36.5,43.1,58.5,64.2,80.3,85.3,94.6,100.,116.1,123.3,136.6,142.3],
    407: [-101.9,-96.5,-83.1,-77.,-70.6,-58.8,-48.,-37.7,-32.,-5.2,5.,6.5,18.7,24.5,36.6,43.1,58.1,64.2,77.4,81.2,87.7,90.6,109.3,114.8,126.2,132.5]
}


def yard(g):
    # Offsets are midpoints between adjacent track pairs, not a fixed grid.
    # Keep the electrical gantries clear of the elevated drop-off road bridges.
    for s,stations in ((1,[
        (239.,[-119.,-77.8,-34.9,7.6,51.3,94.8,137.5,158.]),
        (294.,[-118.,-77.2,-34.8,8.2,51.,93.1,135.2,155.]),
        (349.,[-114.,-75.9,-43.,10.1,50.8,72.2,108.,149.]),
        (407.,[-108.,-89.8,-42.9,-.1,30.6,70.8,99.9,139.]),
    ]),(-1,[
        (239.,[-119.,-77.2,-34.9,7.6,49.9,93.4,135.8,157.]),
        (294.,[-118.,-77.7,-35.3,8.2,49.9,92.5,133.2,153.]),
        (349.,[-114.,-79.2,-38.1,10.4,49.8,90.5,127.3,146.]),
        (407.,[-109.,-81.3,-57.4,-3.5,28.5,68.7,108.3,136.]),
    ])):
        p=station()
        p.section('场区接触网 · 门型横跨和绝缘子',METAL)
        prior=None
        for longitudinal,centres in stations:
            y=longitudinal*s
            for i,x in enumerate(centres):
                h=p.surface(x,y)
                if s==1 and i==len(centres)-1:
                    # The east verge abuts the drainage channel.
                    p.beam((centres[i-1],y,p.surface(centres[i-1],y)+5.1),
                           (x-5.5,y,h+8.14),.19,.23,LIGHT)
                else:
                    p.block(x,y,h+4.64,.38,.43,9.3,LIGHT)
                    p.block(x,y,h+.43,.88,.91,.9,0x9e9e9c,BLANK,STONE)
                if not i:continue
                prev=centres[i-1]
                h0=p.surface(prev,y)
                for z in (8.21,9.16):
                    p.beam((prev,y,h0+z),(x,y,h+z),.22,.2,LIGHT)
                for j in range(11):
                    t0=j/11.;t1=(j+1)/11.
                    a,b=(8.21,9.16) if j%2 else (9.16,8.21)
                    p.beam((prev+t0*(x-prev),y,h0+t0*(h-h0)+a),
                           (prev+t1*(x-prev),y,h0+t1*(h-h0)+b),.093,.1,LIGHT)
            z=np.array([p.surface(x,y) for x in centres])
            wires=[]
            for j,x in enumerate(WIRE_POSITIONS[y]):
                h=np.interp(x,centres,z)
                p.block(x,y,h+7.12,.103,.103,2.27,STEEL)
                p.block(x,y,h+7.85,.29,.31,.51,0x595a55)
                pt=np.array([x,y,h+6.03])
                if prior:
                    start=prior[j]
                    strip(p,[start,pt],.046,STEEL,offsets=(.72,0,.72))
                    upper=[(1-t)*start+t*pt+(0,0,1.19-3.*t*(1.-t)) for t in np.linspace(0,1,5)]
                    strip(p,upper,.051,0x465053,offsets=(.72,0,.72))
                    for k,t in enumerate((.25,.5,.75),1):
                        strip(p,[(1-t)*start+t*pt,upper[k]],.035,STEEL,offsets=(1,0,0))
                wires.append(pt)
            prior=wires
        item='北' if s==1 else '南'
        p.export(g,'成都东站 · '+item+'咽喉区',key='2_-1',source='photo',
                 roadspace=[*p.geo(17.,s*261.),144.,145.,p.co,p.si],
                 replaces=['c'+str(k) for k in CONFLICTS] if s==1 else [])
    for lane,trip in ROUTES.items():
        train(g,lane,*trip)


def train(g,lane,way,direction,centres):
    p=station()
    ys=np.arange(125.,336.,10.)
    rail_height=[p.surface(x,direction*y)+.124 for x,y in zip(centres,ys)]
    def at(u,v,z):
        return (np.interp(v,ys,centres)+u,direction*v,np.interp(v,ys,rail_height)+z)
    paint=0xe6e7e4
    belt=0x24446d if lane!=15 else 0xa43831
    sides=[(-1.43,.58),(-1.59,.78),(-1.66,1.36),(-1.665,2.77),(-1.55,3.17),
           (-1.34,3.45),(-.81,3.67),(0,3.74),(.81,3.67),(1.34,3.45),
           (1.55,3.17),(1.665,2.77),(1.66,1.36),(1.59,.78),(1.43,.58),(-1.43,.58)]
    # Closed sections, with separate noses tapered in width and in height.
    def section(v,width=1.,height=1.):
        return [at(u*width,v,.58+(z-.58)*height) for u,z in sides]
    for j in range(8):
        p.section('展示列车 · 第 %d 辆'%(j+1),METAL)
        start,stop=127.17+25*j,151.83+25*j
        cab=j in (0,7)
        a=start+(8.1 if j==0 else 0)
        b=stop-(8.1 if j==7 else 0)
        tt=np.linspace(a,b,6)
        p.loft([section(v) for v in tt],paint,smooth=True)
        if cab:
            sign=-1 if j==0 else 1
            near=a if j==0 else b
            nose=[(8.1,.02,.065),(7.87,.34,.16),(7.4,.53,.23),(6.3,.71,.34),
                  (4.55,.87,.49),(3.4,.933,.652),(1.7,.98,.88),(.67,1.,.972),(0.,1.,1.)]
            rows=[section(near+sign*l,w,h) for l,w,h in nose]
            p.loft(rows,paint,smooth=True)
            canopy=[]
            for l,w,h in nose[4:8]:
                canopy.append([at(u*w*.805,near+sign*l,.64+(z-.58)*h) for u,z in sides[5:10]])
            p.loft(canopy,0x152b37,BLANK,METAL,smooth=True)
            for s in (-1,1):
                p.beam(at(s*.64,near+sign*7.05,1.37),at(s*1.04,near+sign*6.11,1.56),
                       .28,.2,STEEL)
                p.beam(at(s*.69,near+sign*7.11,1.419),at(s*1.08,near+sign*6.11,1.594),
                       .143,.161,CAP,bulb(WARM,1.92),LED)
        if j<7:
            p.loft([section(stop,.92,.95),section(stop+.34,.92,.95)],STEEL)
        for u in (-1.,1.):
            for h,w,c in ((.81,.225,0x46525b),(1.488,.161,belt),(2.27,.908,0x172e3f)):
                strip(p,[at(1.677*u,v,h) for v in tt],w,c)
            for k,v in enumerate(np.linspace(a+2.57,b-2.57,6 if cab else 10)):
                p.q(at(1.713*u,v-.701,1.935),at(1.713*u,v+.701,1.935),
                    at(1.713*u,v+.701,2.64),at(1.713*u,v-.701,2.64),
                    0x465b65 if k%3 else 0x526b78,bulb(WARM,.357 if k%3 else .22),GLASS)
            for v in (a+1.11,b-1.11):
                p.q(at(1.695*u,v-.55,1.02),at(1.695*u,v+.55,1.02),
                    at(1.695*u,v+.55,2.93),at(1.695*u,v-.55,2.93),0xbfc9cd)
                p.q(at(1.701*u,v-.36,1.87),at(1.701*u,v+.36,1.87),
                    at(1.701*u,v+.36,2.56),at(1.701*u,v-.36,2.56),0x233747)
        for v in (a+2.12,b-2.12):
            p.block(*at(0,v,.476),1.81,2.78,.42,0x2d363b)
            for dv in (-.96,.96):
                for d in (-1,1):
                    p.pipe(at(.87*d,v+dv,.435),at(1.21*d,v+dv,.435),.44,0x272c30,N=8,caps=False)
                    p.pipe(at(1.209*d,v+dv,.435),at(1.238*d,v+dv,.435),.38,0x536067,N=8)
        p.block(*at(0,(a+b)*.5,3.74),1.72,3.36,.29,0xb4bbbc)
        for i in (-1,0,1):
            p.block(*at(0,(a+b)*.5+i*.68,3.899),1.33,.32,.047,STEEL)
        if j in (2,5):
            v=a+4.7
            p.block(*at(0,v,3.72),1.77,3.4,.22,0x495862)
            for d in (-1,1):
                p.beam(at(d*.53,v-.84,3.8),at(d*.43,v+1.32,4.85),.091,.092,STEEL)
                p.beam(at(d*.43,v+1.32,4.85),at(d*.35,v-.67,5.89),.091,.092,STEEL)
            p.block(*at(0,v-.67,5.89),1.9,.153,.126,STEEL)
    cx,cy,cz=at(0.,227.,0.)
    p.xy=p.geo(cx,cy)
    p.elev+=cz
    p.v=np.asarray(p.v)-np.array([cx,cy,cz])
    p.export(g,'成都东站 · %02d 道展示列车'%lane,eastTrain=lane,rail=way,
             source='photo',key='2_-1',interval=[direction*127.,direction*327.])


def audit_conflicts():
    """Compare the hand-reviewed mask against current route and solid geometry."""
    import json
    from pathlib import Path
    from base import data
    import shapely as sh
    import struct
    p=station()
    rows=json.loads(Path('city/v2/solid/2_-1.json').read_text('utf8'))
    raw=Path('city/v2/solid/2_-1.glb').read_bytes()
    end=20+struct.unpack_from('<I',raw,12)[0]
    doc=json.loads(raw[20:end])
    def read(index):
        a=doc['accessors'][index]
        view=doc['bufferViews'][a['bufferView']]
        pos=end+8+view.get('byteOffset',0)+a.get('byteOffset',0)
        size={'SCALAR':1,'VEC3':3}[a['type']]
        dtype={5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
        return np.frombuffer(raw,dtype,offset=pos,count=size*a['count']).reshape(-1,3)
    node=doc['nodes'][0]
    mesh=doc['meshes'][node['mesh']]['primitives'][0]
    v=read(mesh['attributes']['POSITION'])+np.array(node['translation'])
    vertices=np.column_stack(p.local(v[:,0],-v[:,2]))
    triangles=read(mesh['indices'])
    centre=sh.Point(*p.xy)
    lines=[sh.transform(row[1],p.local,interleaved=False) for row in data('traffic/2_-1')[0]
           if row[2]==10 and row[1].distance(centre)<640.]
    rail=sh.union_all(lines)
    near={}
    for i,r in enumerate(rows):
        x,y=p.local(*r[10:12])
        if r[7]!='cbPublic' or not r[1].startswith('c') or r[2]:continue
        if not (-155<x<171 and 227<abs(y)<521):continue
        polygons=sh.polygons(vertices[triangles[rows[i-1][0] if i else 0:r[0]]])
        body=sh.union_all(polygons[sh.area(polygons)>1.e-5])
        distance=body.distance(rail)
        if distance<2.2:near[int(r[1][1:])]=distance
    if near.keys()!=set(CONFLICTS):
        raise ValueError('Manual review required for changed footprints: '+str(near.keys()^set(CONFLICTS)))
    print('Overlapping centre lines',sum(r<1.e-5 for r in near.values()),
          'of',len(near),'maximum clearance',round(max(near.values()),4),'m')

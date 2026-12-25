"""Build only city/v2/places/east.glb, from the repository root.

Run .venv/Scripts/python.exe -B scripts/east.py. The source tile and the
citywide buildings, streets and collision meshes are never rewritten.
"""
from placekit import GLB, publish, np
from east_station import X, N, ANGLE, station, roof, entry, concourse_sides, steps, hall, gallery, rail_cover
from east_square import WEST_OSM, WEST_COVER, EAST_COVER, west, east
from east_blocks import neighbours
from east_yard import yard


REFERENCES = [
    'https://news.sina.com.cn/o/2011-05-07/045022420863.shtml',
    'https://news.sina.com.cn/o/2011-05-03/051022395407.shtml',
    'https://news.sina.com.cn/o/2010-12-05/054618433773s.shtml',
    'https://news.sina.com.cn/c/2010-12-01/055018421836s.shtml',
    'https://www.openstreetmap.org/way/1409671014',
]


def build_station(g):
    shell=[f'w{i}' for i in range(1409671014,1409671020)]
    note='站房约 445.8 × 204 米。檐口按 39 米、起拱最高处按 40.9 米建模，屋顶站名另计。立面、天窗、广场与候车厅按照片推演。可经西入口踏步步行至东广场，未模拟列车运营或地下空间。'
    info=dict(oid=shell[0],span=40.9,source='doc',basis='开站报道与建筑资料',
              use='train_station',key='2_-1',detailText=note,links=REFERENCES)
    p=station()
    roof(p)
    p.export(g,'成都东站',replaces=shell,**info)
    p=station()
    entry(p,-1)
    entry(p,1)
    concourse_sides(p)
    p.export(g,'成都东站 · 四向进站口',roadspace=[X,N,224.,97.,p.co,p.si],**info)
    p=station()
    steps(p)
    hall(p)
    p.export(g,'成都东站 · 高架候车厅',**info)
    p=station()
    gallery(p)
    p.export(g,'成都东站 · 商业夹层',**info)
    p=station()
    rail_cover(p)
    p.export(g,'成都东站 · 站台与无柱雨棚',replaces=['r17923600','r17923599'],
             area=78112.72,key='2_-1',source='photo')
    for draw,label,cx,width,height,old in (
            (west,'西',-328.,130.,107.,WEST_OSM+['c'+str(i) for i in WEST_COVER]),
            (east,'东',262.75,66.,96.,['c'+str(i) for i in EAST_COVER])):
        p=station()
        draw(p)
        c=p.geo(cx,0)
        p.export(g,'成都东站 · '+label+'广场',replaces=old,key='2_-1',
                 roadspace=[*c,width,height,p.co,p.si],source='photo')


def assemble():
    g=GLB(dict(site='成都东站',origin=[X,N],rotation_deg=round(np.degrees(ANGLE),3),
               basis='research/east.md'))
    build_station(g)
    neighbours(g)
    yard(g)
    if not g.tris:raise ValueError('empty model')
    old=[k for obj in g.j['nodes'] for k in obj['extras'].get('replaces',[])]
    if len(old)!=len(set(old)):raise ValueError('duplicated source ID')
    publish(g,'east')


if __name__=='__main__':
    assemble()

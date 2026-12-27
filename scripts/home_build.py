"""Build only the Qiyi City Forest Garden detail from the project root.
Does not mutate source solids, terrain, search records or street panels.
"""
from home_towers import tower
from home_walk import *
from home_park import park
from home_tea import teahouse
from math import isfinite

def build():
    seed.seed(7119)
    planting.seed(73084)
    g=GLB()
    for i in range(8):
        tower(g,i)
    shopfront(g)
    grounds(g)
    park(g)
    teahouse(g)
    rows=[item['extras'] for item in g.j['nodes']]
    ids=[q for r in rows for q in r.get('replaces',[])]
    assert len(ids)==len(set(ids))==8+len(EXTRA)
    assert all(isfinite(r['extent']) for r in rows)
    count=lambda name:sum(len(r.get(name,[])) for r in rows)
    print('replacements',len(ids),'tea seats',count('teaSeats'),'gardens',count('planting'))
    publish(g,'home')

if __name__=='__main__':build()

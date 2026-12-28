"""Rebuild the individual landmark without editing streets or base solids."""
from nature_shell import *
from nature_bridge import *
from nature_plaza import terrace
from nature_green import landscape
from nature_foyer import DINOS

def build():
    g=GLB({'site':'成都自然博物馆','survey':False,
        'modelNotes':'research/nature.md','floorDatum':Z,
        'relief':'Mapzen Terrain Tiles. GMTED2010 and SRTM courtesy of USGS. '
                 '49 x 43 resampled points, 25 m quantisation, exaggerated relief.'})
    g.j['asset']['copyright']+=' | Mapzen Terrain Tiles, USGS GMTED2010 / SRTM'
    for k in ROCKS:rock(g,k)
    public_hall(g)
    # Keep the optional telescope interaction tied to the exported mesh.
    # World coordinates are east, north, altitude, all in metres. The start
    # is the walking surface, and each target is the centre of the breast.
    site=Site()
    def world(u,v,z):
        return [round(k,4) for k in (*site.geo(*h(u,v)[:2]),Z+z)]
    g.j['nodes'][-1]['extras']['natureGame']={
        'start':world(.41,20.3,0.),
        'targets':[[*world(u,v,z),span] for u,v,z,span,*_ in DINOS]}
    print('natureGame',g.j['nodes'][-1]['extras']['natureGame'])
    skywalk(g)
    entrance(g)
    terrace(g)
    landscape(g)
    rows=[n['extras'] for n in g.j['nodes']]
    ids=[k for row in rows for k in row.get('replaces',[])]
    assert len(set(ids))==len(ids) and {osm(i) for i in range(24,32)}.issubset(ids)
    count=lambda k:sum(len(row.get(k,[])) for row in rows)
    print('masks',ids,'trees',count('planting'),'lights',count('pools'))
    publish(g,'nature')

if __name__=='__main__':build()

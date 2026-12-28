"""Build the offline Du Fu cottage GLB, with no source-tile downloads."""
from caotang_yard import cottage
from caotang_pavilion import pavilion
from caotang_alley import alley
from caotang_wings import wings,water,ground_plane,main_sequence,GLB,publish
from caotang_garden import garden
from caotang_game import waypoints
from caotang_site import BASE,TURN

def build():
    g=GLB()
    g.j['extras']=dict(floorDatum=BASE,turnDegrees=TURN,survey=False,
                      horizontal='OSM contributors / ODbL',
                      description='地面高程、形体细节与八站游线为模型估算')
    ground_plane(g)
    water(g)
    main_sequence(g)
    cottage(g)
    pavilion(g)
    alley(g)
    wings(g)
    garden(g)
    g.j['nodes'][0]['extras']['caotangGame']=waypoints()
    return g

if __name__=='__main__':
    publish(build(),'caotang')

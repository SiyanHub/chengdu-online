"""Build the self-contained Wuhou Shrine and Jinli detail mesh from project root.
All original terrain, road and building tiles remain untouched.
"""
from wuhou_jinli import *
from wuhou_bamboo import bamboo

def build():
    seed.seed(85487)
    model=GLB()
    entry(model)
    outer_yard(model)
    crossing(model)
    wing(model,'w1203841544',16.17,61.543,21.537,6.963)
    wing(model,'w1203841545',-16.28,62.002,19.323,6.824)
    for e in SIDE:gallery(model,e)
    hall(model)
    crossing(model,True)
    wing(model,'w653532217',18.045,135.814,21.15,6.841,pi,True,(24.236,146.369,14.209,9.457,-pi/2))
    wing(model,'w653532218',-18.778,136.443,25.948,6.95,pi,True,(-25.438,147.24,14.583,11.455,pi/2))
    hall(model,True)
    jinli(model)
    bamboo(model)
    publish(model,'wuhou')

if __name__=='__main__':build()

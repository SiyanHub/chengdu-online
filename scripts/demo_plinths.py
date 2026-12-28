"""Authoring only. Form small local plinths for the independent theatre sets.

Keep the heights under the handmade props on a five-centimetre grid. Fade the
outer cells into the fictional circuit. No imagery, identifiers or geographic
transform are written to a theatre asset. The public build reads the output.
"""
from pathlib import Path
import json
import numpy as np
import rasterio
from rasterio.windows import Window

DEST=Path('demo/plinths.json')
# Stage centre, stage base, columns and rows on either side of that base.
SITES={
    'home':(10240,18176,-7.4,7,4),
    'town':(25168,-2208,10,15,10),
    'kuanzhai':(-1184,704,-1.5,9,7),
    'daci':(1728,-448,-8,8,8),
    'resblock24':(5088,-864,-5.4,7,6),
    'nature':(7520,2304,6.25,6,7),
    'caotang':(-3712,320,8,9,7),
    'resblockflamenco':(-16608,15424,54.8,9,8)
}

def build():
    doc={}
    with rasterio.open('city/Chengdu_ground.tif') as raster:
        for key,(x,n,base,cols,rows) in SITES.items():
            row,col=raster.index(x,n)
            west,up=raster.xy(row-rows,col-cols)
            assert raster.transform.a==32 and raster.transform.e==-32
            data=raster.read(1,window=Window(col-cols,row-rows,2*cols+1,2*rows+1))
            data=np.round((data-500-base)*20).astype(np.int32)
            assert np.abs(data).max()<1000
            print(key,round(west-x),round(n-up),data.shape,float(data.min()/20),float(data.max()/20))
            doc[key]=[round(west-x),round(n-up),data.tolist()]
    DEST.write_text(json.dumps(doc,separators=(',',':'))+'\n',encoding='utf-8')

if __name__=='__main__':
    build()

"""Second numbered sample, a low-rise garden development in Pidu."""
from resblock_source import capture_site
TWO='resblockflamenco'
SITE_ID='w536690419'
KEY_F='-4_4'
REF_F=[TWO,-16612,15440,2150]
TITLE='龙湖·弗莱明戈一期'
NUMBER_F={j+1:'w130809'+str(k)for j,k in enumerate([
 3881,3877,3873,3874,3875,3876,3878,3879,3883,3882,3880,
 3889,3890,3891,3888,3886,3887,3884,3885,3894,3895,3893,3892,3872])}
def capture_flats():
 from base import data,xy
 area=next(xy(g)for g,t,i in data('land')if i==SITE_ID)
 area=area.buffer(10)
 gg,ids,_,_=data('cb/'+KEY_F)
 candidates=set('c'+str(int(i))for i,g in zip(ids,gg)if area.intersects(g))
 capture_site(KEY_F,SITE_ID,NUMBER_F,[],candidates,[],REF_F,TITLE,'sourceF.json',True)
if __name__=='__main__':capture_flats()

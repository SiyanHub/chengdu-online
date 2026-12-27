"""Snapshot two more skyline study areas, kept separate from the first package."""
from pathlib import Path
import json
CHECKS=Path('checks/skyline_more')
TX='tianxiang';JY='jinchengyi'
FOCUS={
 TX:('0_-3',197,-11654,141,('w1307164284','w544847786','w657848082','r17928330')),
 JY:('0_-4',1094,-15247,197,('w946734508',))}
def save_extra(filename,obj):
 CHECKS.mkdir(exist_ok=True,parents=True)
 (CHECKS/filename).write_text(json.dumps(obj,ensure_ascii=False,separators=(',',':'),allow_nan=False),encoding='utf8')
def read_extra(filename):
 return json.loads((CHECKS/filename).read_text(encoding='utf8'))
if __name__=='__main__':
 import skyline_source as source
 source.SITES=FOCUS
 source.write=save_extra
 source.capture()

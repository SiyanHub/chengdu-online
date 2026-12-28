"""Generate only the small northbound bus alignment used in the full city.
Requires local traffic caches built by scripts/transport_index.py. The
published route configuration is derived from OpenStreetMap under ODbL.
"""
from pathlib import Path
import json
import math
import pickle

import numpy as np
from shapely import Point

ROOT = Path(__file__).resolve().parents[1]
# Relation 20229934 only gives a partial route. Verify the six consecutive
# platforms, then follow the one-way streets on the same surface layer.
PLATFORMS = [13568914258, 13568914259, 13568914260, 12558987007, 4826939423, 10688712560]
WAYS = [
    # OSM way, target lane offset from the local road centreline in metres
    (538608186, 3.21), (561000357, 9.36), (1479649445, 1.69),
    (832110479, 1.69), (832110478, 1.69), (1011006488, 1.75),
    (1381986709, 1.72), (577406968, 1.66), (114412861, 4.87),
    (135980651, 4.96), (1309526584, 5.08), (1369175162, 5.12),
]


# Pull in at the kerb for each service stop. Each entry is (along-road
# distance, additional offset, approach, departure) in local metres.
BAYS = {
    0: [(930.90, .23, 34, 38)],
    1: [(32.62, 1.58, 21, 46), (393.26, 1.52, 46, 43)],
    5: [(70.62, .46, 30, 32)],
    10: [(145.39, .53, 27, 29)],
    11: [(26.76, .608, 17, 24)],
}


def lane(index, d, length):
    width = WAYS[index][1]
    # Move to the through lane before the two wide left turns.
    if index == 0:
        width = 1.2 + (width - 1.2) * min(1, max(0, (length - d - 13) / 72))
    if index == 2:
        width = 1.12 + (width - 1.12) * min(1, max(0, (length - d - 17) / 73))
    if index == 3:
        width = 1.12
    if index == 4:
        width = 1.12 + (width - 1.12) * min(1, max(0, (d - 20) / 81))
    if index == 8:
        width = 1.66 + (width - 1.66) * min(1, d / 68)
    if index == 1:
        width = 6.64 + (width - 6.64) * min(1, d / 33)
    if index == 10:
        width = 4.15 + (width - 4.15) * min(1, (length - d) / 23)
    if index == 11:
        width = 4.15 + (width - 4.15) * min(1, d / 24)
    if index in (1, 9):
        blend = min(1, max(0, (length - d - 21) / 71))
        end = 3.34 if index == 1 else 1.28
        width = end + (width - end) * blend * blend * (3 - 2 * blend)
    if index == 10:
        width = 1.65 + (width - 1.65) * min(1, d / 112)
    for at, delta, start, end in BAYS.get(index, []):
        blend = 1 - min(1, max(0, (abs(at - d) - 9) / (start if d < at else end)))
        width += delta * blend * blend * (3 - 2 * blend)
    # The in-game facade at this block extends over the outside lane.
    # Leave the stop on a smooth merge, run one lane in, then ease back.
    if index == 1:
        f = max(0, min(1, (d - 34) / 44, (180 - d) / 56))
        width -= 4.45 * f * f * (3 - 2 * f)
    return width


def alignment(ways):
    points = []
    for i, (ident, _) in enumerate(WAYS):
        row = ways[ident]
        if row[7] != 1 or row[4] != (1 if i == 3 else 0):
            raise ValueError('Re-check one-way carriageway and bridge layer', ident)
        path = row[1]
        if i and math.dist(path.coords[0], ways[WAYS[i-1][0]][1].coords[-1]) > .2:
            raise ValueError('Disconnected street', ident)
        ds = {path.project(Point(*p)) for p in path.coords}
        if i == 0:
            ds.update(path.length - v for v in [13, 85])
        if i == 2:
            ds.update(path.length - v for v in [17, 42, 65, 90])
        if i == 4:
            ds.update([20, 46, 74, 101])
        if i in (1, 9):
            ds.update(path.length - v for v in [21, 44, 67, 92])
        if i == 10:
            ds.update([57, 92, 112])
        for at, _, start, end in BAYS.get(i, []):
            for k in (0, .25, .50, .75, 1):
                if not (i == 1 and at < 50 and k > .5):
                    ds.add(max(0, at - 9 - k * start))
                ds.add(min(path.length, at + 9 + k * end))
        if i == 1:
            ds.update([34, 45, 56, 67, 78, 124, 138, 152, 166, 180])
        for d in sorted(ds):
            x, n = path.interpolate(d).coords[0]
            if i == 0 and x < -1516 or i == len(WAYS)-1 and n > -65:
                continue
            if points and d < .01:
                continue
            points.append((np.array([x, n]), lane(i, d, path.length), i, d))
    shifted = []
    for i, (p, w, k, d) in enumerate(points):
        a = p - points[i-1][0] if i else points[1][0] - p
        b = points[i+1][0] - p if i < len(points)-1 else a
        a, b = a / np.linalg.norm(a), b / np.linalg.norm(b)
        right = lambda v: np.array([v[1], -v[0]])
        # Intersect the two offset lines for a sharp corner. Nearly
        # straight joins share a blended offset instead of a long miter.
        w2 = lane(k+1, 0, ways[WAYS[k+1][0]][1].length) if i < len(points)-1 and points[i+1][2] != k else w
        if a @ b < .85:
            pos = np.linalg.solve(np.stack([right(a), right(b)]), [w, w2])
        else:
            pos = (right(a) * w + right(b) * w2) / (1 + a @ b)
        x, n = p + pos
        if shifted and math.dist((x, -n), shifted[-1]) < .22:
            continue
        shifted.append([round(float(x), 2), round(float(-n), 2)])
    return shifted


def make():
    ways, stops = {}, {}
    for tile in ['-1_-1', '0_-1', '-1_0', '0_0']:
        with (ROOT / 'cache' / 'traffic' / (tile + '.pkl')).open('rb') as source:
            rows, items = pickle.load(source)
        for row in rows:
            if row[0] in {'w'+str(i) for i, _ in WAYS}:
                ways[int(row[0][1:])] = row
        for row in items:
            if row[7] == 'bus_stop' and row[8].startswith('n'):
                stops[int(row[8][1:])] = row
    stations = []
    for key in PLATFORMS:
        x,n,dx,dn,w,rank,sign,kind,oid,label,drive = stops[key]
        if sign != 1 or drive != 1 or not label:
            raise ValueError('Re-check platform orientation', key)
        name = label.replace('(', '（').replace(')', '）')
        stations.append([name, round(x, 2), round(-n, 2), round(dx, 5), round(-dn, 5)])
    def array(name, rows):
        body = ',\n'.join(' '+json.dumps(v, ensure_ascii=False, separators=(',', ':')) for v in rows)
        return 'export const '+name+'=[\n'+body+'\n]\n'
    out = ('// Game alignment, metres east and south. Generated by scripts/bus-prepare.py.\n'
           '// © OpenStreetMap contributors, ODbL 1.0. https://www.openstreetmap.org/copyright\n'
           '// Platform names, adjusted shelter centres and road directions.\n' +
           array('platforms', stations) + '\n// Derived lane controls, not a recorded vehicle trace.\n' +
           array('alignment', alignment(ways)))
    (ROOT / 'viewer' / 'next' / 'busLine.mjs').write_text(out, encoding='utf8', newline='\n')


if __name__ == '__main__':
    make()

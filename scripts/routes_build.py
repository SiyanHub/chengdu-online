"""Build the simulator's offline car graph from the same sources as transport.py.

Run once with the project Python environment. No network, tile rebuild or
changes to the source data. Default output is city/v2/route/drive.bin.
"""
from collections import Counter, defaultdict
import argparse
import gzip
import json
import math
from pathlib import Path
import re
import struct
import time

import numpy as np
import osmium
import shapely as sh

from base import data, label, num, proj
from terrain import raster, sample
from zq_layout import revised


DRIVE = {'motorway', 'trunk', 'primary', 'secondary', 'tertiary',
         'residential', 'unclassified', 'service', 'living_street', 'road'}
CLOSED = {'private', 'no', 'permit', 'agricultural', 'forestry', 'delivery',
          'emergency', 'bus', 'psv', 'military'}
BARRIERS = {'block', 'bollard', 'cycle_barrier', 'turnstile', 'stile',
            'fence', 'gate', 'lift_gate', 'swing_gate', 'sally_port', 'bar'}
ONE, BRIDGE, LOCAL, LINK = 16, 32, 64, 128


def access(tags):
    return next((tags[k] for k in ('motorcar', 'motor_vehicle', 'vehicle', 'access') if k in tags), '')


def key_of(ref):
    return int(ref[1:])


def roads(stats):
    """Retain the rendered widths, directions, junctions and bridge layers.

    Unlike loading raw highways indiscriminately, cache/traffic already
    excludes underground tunnels, abandoned roads and landmark corrections.
    A way duplicated in multiple viewing tiles is kept exactly once.
    """
    sources = {key_of(k): (g, tags) for g, tags, k in data('road')}
    seen = set()
    by_way = defaultdict(list)
    for path in sorted(Path('cache/traffic').glob('*.pkl')):
        for record in data('traffic/' + path.stem)[0]:
            oid, g, rank, width, level, ends, lanes, direction, _, speed = record
            if not 3 <= rank <= 9 or (oid, g) in seen:
                continue
            seen.add((oid, g))
            stats['candidate_ways'] += 1
            ident = key_of(oid)
            _, tags = sources[ident]
            mode = tags['highway']
            if mode.removesuffix('_link') not in DRIVE or level < 0 or g.length < .26:
                stats['non_driving'] += 1
                continue
            permit = access(tags)
            if permit in CLOSED or (0 < num(tags.get('maxwidth')) < 2.2
                                     or 0 < num(tags.get('maxheight')) < 2.05 or width < 3.0):
                stats['restricted'] += 1
                continue
            name = '玉林东路' if oid == 'w265592587' else label(tags).strip()
            if len(name) > 55 or re.search(r'@|微信|电话|https?:|\d{6}', name):
                name = ''
            local = permit in ('customers', 'destination') or tags.get('service') in (
                'driveway', 'parking_aisle', 'drive-through')
            flags = (rank | ONE * bool(direction) | BRIDGE * bool(level)
                     | LOCAL * local | LINK * mode.endswith('_link'))
            geom = revised(oid, g)
            by_way[ident].append((geom, flags, width, lanes, direction, speed, name))
            stats['oneway'] += int(bool(direction))
            stats['reverse_oneway'] += int(direction == -1)
            stats['elevated'] += int(bool(level))
    if len(by_way) < 1000:
        raise RuntimeError('Missing or incomplete cache/traffic')
    return sources, by_way


def osm_topology(path, wanted, stats):
    """Read actual OSM node IDs. Never connect lines just because they cross."""
    refs, barriers, turns = {}, set(), defaultdict(list)
    stream = osmium.FileProcessor(str(path), osmium.osm.WAY)
    for way in stream.with_filter(osmium.filter.KeyFilter('highway')):
        if way.id in wanted:
            refs[way.id] = [n.ref for n in way.nodes]
    missing = wanted.keys() - refs.keys()
    if missing:
        raise RuntimeError(f'PBF and road cache mismatch on {len(missing)} ways')
    stream = osmium.FileProcessor(str(path), osmium.osm.NODE)
    for node in stream.with_filter(osmium.filter.KeyFilter('barrier')):
        if node.tags['barrier'] in BARRIERS and access(node.tags) not in ('permissive', 'yes'):
            barriers.add(node.id)
    stream = osmium.FileProcessor(str(path), osmium.osm.RELATION)
    for item in stream.with_filter(osmium.filter.TagFilter(('type', 'restriction'))):
        ways = [m.ref for m in item.members if m.type == 'w']
        if not any(q in wanted for q in ways):
            continue
        if any(x.strip() in ('motorcar', 'motor_vehicle', 'vehicle') for x in item.tags.get('except', '').split(';')):
            continue
        kind = (item.tags.get('restriction:motorcar') or item.tags.get('restriction:motor_vehicle')
                or item.tags.get('restriction', ''))
        left = [m.ref for m in item.members if m.type == 'w' and m.role == 'from']
        right = [m.ref for m in item.members if m.type == 'w' and m.role == 'to']
        via = [m.ref for m in item.members if m.type == 'n' and m.role == 'via']
        if not left or not right or len(via) != 1 or not kind.startswith(('no_', 'only_')):
            stats['incomplete_restrictions'] += 1
            continue
        stats['via_node_restrictions'] += 1
        for a in left:
            turns[via[0]].append((a, set(right), kind))
    return refs, barriers, turns


def point_key(x, n):
    return round(x, 3), round(n, 3)


def original_ids(coords, source, refs):
    # The extractor clipped border ways. Synthetic intersection nodes on
    # that boundary may terminate a trip, but cannot join another road.
    raw = sh.get_coordinates(source)
    if len(raw) == len(coords) == len(refs):
        x0, n0 = proj.transform(*raw[0])
        x1, n1 = proj.transform(*raw[-1])
        if math.hypot(x0 - coords[0][0], n0 - coords[0][1]) < .005 and \
                math.hypot(x1 - coords[-1][0], n1 - coords[-1][1]) < .005:
            return refs
    original = {point_key(x, n): node for (x, n), node in zip(zip(*proj.transform(*raw.T)), refs)}
    return [original.get(point_key(x, n), 0) for x, n in coords]


def profiles(h, ways):
    # Only elevated ribbons need stored heights. Retain the real segment
    # samples in cache/spans, including road ramps, rather than fitting a
    # flat bridge above a potentially changing terrain surface.
    rows = defaultdict(list)
    for f in sorted(Path('cache/spans').glob('*.pkl')):
        for oid, rank, _, _, xy, _, top, _ in data('spans/' + f.stem):
            if 3 <= rank <= 9 and key_of(oid) in ways:
                rows[key_of(oid)].append((xy, top - sample(h, *xy.T)))
    return rows


def align(g, coords, ids, pieces):
    # Include extra points generated by segmentize() and tile clipping.
    # The original OSM vertices still provide the only legal junctions.
    by_position = {point_key(x, n): node for (x, n), node in zip(coords, ids)}
    if len(pieces) == 1:
        xy, deck = pieces[0]
        if np.linalg.norm(xy[0] - coords[0]) < .005 and np.linalg.norm(xy[-1] - coords[-1]) < .005:
            return xy, [by_position.get(point_key(x, n), 0) for x, n in xy], deck
    batch = []
    for xy, deck in pieces:
        length = np.linalg.norm(np.diff(xy, axis=0), axis=1).sum()
        if g.distance(sh.Point(xy[len(xy)//2])) > .01:
            continue
        start = g.project(sh.Point(xy[0]))
        if start + length > g.length + .02:
            continue
        batch.append((start, xy, deck))
    if not batch:
        return None
    batch.sort(key=lambda r: r[0])
    xy = np.concatenate([r[1] for r in batch])
    deck = np.concatenate([r[2] for r in batch])
    keep = np.r_[True, np.linalg.norm(np.diff(xy, axis=0), axis=1) > .01]
    xy = xy[keep]
    if (np.linalg.norm(xy[0] - coords[0]) > .1 or np.linalg.norm(xy[-1] - coords[-1]) > .1 or
            np.linalg.norm(np.diff(xy, axis=0), axis=1).max(initial=0) > 14.04):
        return None
    return xy, [by_position.get(point_key(x, n), 0) for x, n in xy], deck[keep]


def grade_blocks(h, xy, deck):
    # DriveWorld rejects a longitudinal slope above .24. Test the same
    # terrain interpolation every ~10 m, rejecting a link on a sustained
    # over-steep grade while allowing sub-metre rounding at bridge joints.
    lengths = np.linalg.norm(np.diff(xy, axis=0), axis=1)
    counts = np.maximum(1, np.ceil(lengths / 10).astype('i4'))
    knots = np.r_[0, counts.cumsum()]
    rows = np.arange(knots[-1] + 1)
    x, n = (np.interp(rows, knots, v) for v in xy.T)
    heights = sample(h, x, n)
    if deck is not None:
        heights += np.interp(rows, knots, deck)
    climb = np.maximum.reduceat(np.abs(np.diff(heights)), knots[:-1])
    return lengths, np.flatnonzero((climb > .234 * lengths / counts + .012) & (climb > .115))


def encode_varint(packet, d):
    q = (d << 1) ^ (d >> 31)
    while q >= 128:
        packet.append(128 | (q & 127))
        q >>= 7
    packet.append(q)


class Graph:
    def __init__(self, barriers, restrictions, stats):
        self.stats = stats
        self.names = {'': 0}
        self.next_id = 0
        self.vertices = {}
        self.forbidden = set()
        self.barriers = barriers
        self.restrictions = restrictions
        self.turns = defaultdict(list)
        self.data = bytearray()
        self.prev = (0, 0)
        self.count = self.points = 0

    def node(self, key, deck, new=False):
        # Split both sides of a barrier even if it is a vertex on a long
        # OSM way. Different levels at a shared node cannot connect unless
        # the surfaces really do meet at the end of a ramp.
        shared = key and key not in self.barriers and not new
        if shared:
            for height, node in self.vertices.get(key, []):
                if abs(deck - height) < .57:
                    return node
        node = self.next_id
        if shared:
            self.vertices.setdefault(key, []).append((deck, node))
        self.next_id += 1
        return node

    def add(self, ident, record, points, start, end, a, b):
        _, flags, width, lanes, direction, speed, name = record
        if direction < 0:
            start, end, a, b = end, start, b, a
            points.reverse()
        if len(points) < 2:
            return
        points = [p for i, p in enumerate(points) if not i or p[:2] != points[i-1][:2]]
        if len(points) < 2:
            return
        name_id = self.names.setdefault(name, len(self.names))
        arc = 2 * self.count
        if a in self.restrictions:
            self.turns[a].append((start, ident, arc, True))
            if not flags & ONE:
                self.turns[a].append((start, ident, arc + 1, False))
        if b in self.restrictions:
            self.turns[b].append((end, ident, arc, False))
            if not flags & ONE:
                self.turns[b].append((end, ident, arc + 1, True))
        self.data.extend(struct.pack('<IIHBBBBH', start, end, name_id, flags,
                                     min(255, round(4 * width)), lanes, max(0, min(speed, 150)), len(points)))
        x, n = self.prev
        for east, north, deck in points:
            encode_varint(self.data, east - x)
            encode_varint(self.data, north - n)
            if flags & BRIDGE:
                self.data.extend(struct.pack('<H', deck))
            x, n = east, north
        self.prev = x, n
        self.count += 1
        self.points += len(points)

    def edges(self, ident, record, xy, ids, deck, shared, h):
        lengths, blocked = grade_blocks(h, xy, deck)
        if len(blocked):
            self.stats['steep_segments'] += len(blocked)
        bad = set(map(int, blocked))
        points = [(round(x*20), round(n*20), round(deck[i]*40) if deck is not None else 0)
                  for i, (x, n) in enumerate(xy)]
        start = self.node(ids[0], points[0][2]/40)
        prev, span = 0, 0.
        for j in range(1, len(points)):
            span += lengths[j-1]
            if j-1 in bad:
                prev, start, span = j, self.node(ids[j], points[j][2]/40), 0.
                continue
            if j == len(points)-1 or ids[j] in shared or j in bad or span > 850:
                end = self.node(ids[j], points[j][2]/40)
                self.add(ident, record, points[prev:j+1], start, end, ids[prev], ids[j])
                prev, span = j, 0.
                start = (self.node(ids[j], points[j][2]/40) if ids[j] in self.barriers else end)

    def prohibit(self):
        for key, rules in self.restrictions.items():
            for via, way, arc, outgoing in self.turns[key]:
                if outgoing:
                    continue
                for left, targets, kind in rules:
                    if way != left:
                        continue
                    for node, other, goal, is_out in self.turns[key]:
                        if not is_out or node != via:
                            continue
                        match = other in targets
                        if match and other == way and kind.endswith('u_turn'):
                            match = goal == (arc ^ 1)
                        if match != kind.startswith('only_'):
                            self.forbidden.add((arc, goal))

    def pack(self):
        self.prohibit()
        raw = bytearray(struct.pack('<4s5I', b'CDR1', self.next_id, self.count, self.points,
                                    len(self.names), len(self.forbidden)))
        for name in self.names:
            encoded = name.encode('utf-8')
            raw.extend(struct.pack('<H', len(encoded)))
            raw.extend(encoded)
        raw.extend(self.data)
        for pair in sorted(self.forbidden):
            raw.extend(struct.pack('<II', *pair))
        out = gzip.compress(raw, compresslevel=6, mtime=0)
        self.stats.update(nodes=self.next_id, links=self.count, points=self.points,
                          names=len(self.names), turn_pairs=len(self.forbidden),
                          raw_bytes=len(raw), compressed_bytes=len(out))
        return out


def build(pbf):
    start = time.perf_counter()
    stats = Counter()
    src, ways = roads(stats)
    print('Driving ways', len(ways), flush=True)
    refs, barriers, turns = osm_topology(pbf, ways, stats)
    incidence = Counter(node for ids in refs.values() for node in ids)
    shared = {key for key, count in incidence.items() if count >= 2}
    shared.update(barriers)
    shared.update(turns)
    stats['barrier_nodes'] = len(incidence.keys() & barriers)
    del incidence
    h = raster('h')
    decks = profiles(h, ways)
    print('Junctions and profiles', len(shared), len(decks), flush=True)
    graph = Graph(barriers, turns, stats)
    for i, (ident, records) in enumerate(ways.items()):
        for record in records:
            geom, flags = record[:2]
            xy = sh.get_coordinates(geom)
            ids = original_ids(xy, src[ident][0], refs[ident])
            deck = None
            if flags & BRIDGE:
                aligned = align(geom, xy, ids, decks[ident])
                if aligned is None:
                    stats['missing_deck_profile'] += 1
                    continue
                xy, ids, deck = aligned
            graph.edges(ident, record, xy, ids, deck, shared, h)
        if (i+1) % 20000 == 0:
            print('Processed', i+1, 'ways', graph.count, 'links', flush=True)
    output = graph.pack()
    print(json.dumps(stats, indent=2, sort_keys=True))
    print('Built in', round(time.perf_counter()-start, 1), 'seconds')
    return output


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pbf', type=Path, default=Path('raw/sichuan.osm.pbf'))
    parser.add_argument('--out', type=Path, default=Path('city/v2/route/drive.bin'))
    parser.add_argument('--check', action='store_true', help='Rebuild and compare without writing')
    args = parser.parse_args()
    payload = build(args.pbf)
    if args.check:
        if gzip.decompress(payload) != gzip.decompress(args.out.read_bytes()):
            raise SystemExit('Graph differs from checked output')
        print('Graph verified')
    else:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        tmp = args.out.with_suffix('.bin.part')
        tmp.write_bytes(payload)
        tmp.replace(args.out)
        print('Wrote', args.out)

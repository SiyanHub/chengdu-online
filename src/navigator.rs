//! Offline driving directions in the rendered city. Inputs are local grid
//! metres (east, north) and elevation relative to the terrain under the car.
//! Topology comes from shared OSM nodes, not intersecting screen-space lines.
//! Only intended for the game. See scripts/routes_build.py for input data.
use std::cmp::Ordering;
use std::collections::{BinaryHeap, HashMap, HashSet};

const ONE: u8 = 16;
const BRIDGE: u8 = 32;
const LOCAL: u8 = 64;
const LINK: u8 = 128;
const NONE: u32 = u32::MAX;
const CELL: f32 = 256.;
const MAX_DISTANCE: f32 = 270.;

#[derive(Debug, PartialEq)]
#[repr(i32)]
pub enum Error {
    BadGraph = -1,
    OffRoad = -2,
    NoDestination = -3,
    Disconnected = -4,
    BadInput = -5,
}

/// A NaN deck is allowed for a target selected on a two-dimensional map.
#[derive(Clone, Copy, Debug)]
pub struct Position {
    pub x: f32,
    pub n: f32,
    pub deck: f32,
}

impl Position {
    fn cell(self) -> (i32, i32) {
        (
            (self.x / CELL).floor() as i32,
            (self.n / CELL).floor() as i32,
        )
    }

    fn distance(self, b: Self) -> f32 {
        ((self.x - b.x).powi(2) + (self.n - b.n).powi(2)).sqrt()
    }

    fn offset(self, b: Self, t: f32) -> Self {
        Self {
            x: self.x + (b.x - self.x) * t,
            n: self.n + (b.n - self.n) * t,
            deck: self.deck + (b.deck - self.deck) * t,
        }
    }
}

#[derive(Clone, Copy)]
struct Point {
    p: Position,
    s: f32,
}

#[derive(Clone, Copy)]
struct Road {
    nodes: [u32; 2],
    start: u32,
    count: u16,
    name: u16,
    flags: u8,
    width: u8,
    lanes: u8,
    unit_cost: f32,
}

impl Road {
    fn end(self, arc: u32) -> usize {
        self.nodes[1 - (arc & 1) as usize] as usize
    }

    fn width(self) -> f32 {
        self.width as f32 * 0.25
    }

    fn rank(self) -> u8 {
        self.flags & 15
    }
}

#[derive(Clone, Copy)]
struct Snap {
    arc: u32,
    /// Chainage in the direction of travel, including for reversed arcs.
    s: f32,
    d: f32,
    heading: f32,
    score: f32,
}

#[derive(Clone, Copy)]
struct State {
    arc: u32,
    cost: f32,
    bound: f32,
}

impl PartialEq for State {
    fn eq(&self, other: &Self) -> bool {
        self.cmp(other) == Ordering::Equal
    }
}
impl Eq for State {}
impl PartialOrd for State {
    fn partial_cmp(&self, b: &Self) -> Option<Ordering> {
        Some(self.cmp(b))
    }
}
impl Ord for State {
    fn cmp(&self, b: &Self) -> Ordering {
        b.bound
            .total_cmp(&self.bound)
            .then_with(|| b.arc.cmp(&self.arc))
    }
}

struct Reader<'a>(&'a [u8]);

impl Reader<'_> {
    fn take(&mut self, n: usize) -> Result<&[u8], Error> {
        let (chunk, rest) = self.0.split_at_checked(n).ok_or(Error::BadGraph)?;
        self.0 = rest;
        Ok(chunk)
    }

    fn byte(&mut self) -> Result<u8, Error> {
        Ok(self.take(1)?[0])
    }

    fn small(&mut self) -> Result<u16, Error> {
        Ok(u16::from_le_bytes(self.take(2)?.try_into().unwrap()))
    }

    fn word(&mut self) -> Result<u32, Error> {
        Ok(u32::from_le_bytes(self.take(4)?.try_into().unwrap()))
    }

    fn delta(&mut self) -> Result<i32, Error> {
        let mut d = 0;
        for shift in (0..28).step_by(7) {
            let v = self.byte()?;
            d |= i32::from(v & 127) << shift;
            if v < 128 {
                return Ok((d >> 1) ^ -(d & 1));
            }
        }
        Err(Error::BadGraph)
    }
}

pub struct Network {
    roads: Vec<Road>,
    points: Vec<Point>,
    head: Vec<u32>,
    next: Vec<u32>,
    forbidden: HashSet<(u32, u32)>,
    bins: HashMap<(i32, i32), Vec<u32>>,
}

impl Network {
    pub fn decode(bytes: &[u8]) -> Result<Self, Error> {
        let mut src = Reader(bytes);
        if src.take(4)? != b"CDR1" {
            return Err(Error::BadGraph);
        }
        let n = src.word()? as usize;
        let roads = src.word()? as usize;
        let points = src.word()? as usize;
        let names = src.word()?;
        let turns = src.word()? as usize;
        if n == 0
            || n > 600_000
            || roads == 0
            || roads > 650_000
            || points > 3_500_000
            || names > 65536
            || turns > 100_000
            || 16 * roads + 2 * points + 8 * turns > bytes.len()
        {
            return Err(Error::BadGraph);
        }
        // Names remain in the worker and are referenced by a compact index.
        for _ in 0..names {
            let size = src.small()? as usize;
            src.take(size)?;
        }
        let mut state = Self {
            roads: Vec::with_capacity(roads),
            points: Vec::with_capacity(points),
            head: vec![NONE; n],
            next: vec![NONE; 2 * roads],
            forbidden: HashSet::with_capacity(turns),
            bins: HashMap::with_capacity((roads / 2).min(100_000)),
        };
        let (mut x, mut north) = (0i32, 0i32);
        for id in 0..roads {
            let nodes = [src.word()?, src.word()?];
            let name = src.small()?;
            let flags = src.byte()?;
            let width = src.byte()?;
            let lanes = src.byte()?;
            let speed = src.byte()?;
            let count = src.small()?;
            let rank = flags & 15;
            if nodes.iter().any(|&q| q as usize >= n)
                || name as u32 >= names
                || !(3..=9).contains(&rank)
                || width < 12
                || !(1..=15).contains(&lanes)
                || count < 2
                || state.points.len() + count as usize > points
            {
                return Err(Error::BadGraph);
            }
            let mut pace: f32 = [0., 0., 0., 17., 28., 39., 47., 57., 66., 72.][rank as usize];
            if speed != 0 {
                pace = pace.min((speed as f32).max(8.));
            }
            if flags & LINK != 0 {
                pace = pace.min(37.);
            }
            // Treat service and living streets as access links, rather than
            // encouraging shortcuts across narrow yards or gated driveways.
            if flags & LOCAL != 0 || rank == 3 {
                pace = pace.min(9.);
            }
            if width < 19 {
                pace = pace.min(19.);
            }
            let road = Road {
                nodes,
                start: state.points.len() as u32,
                count,
                name,
                flags,
                width,
                lanes,
                // At least one unit per metre so a straight-line heuristic
                // remains admissible regardless of speed or road class.
                unit_cost: 72. / pace,
            };
            let mut s = 0.;
            for j in 0..count {
                x += src.delta()?;
                north += src.delta()?;
                let deck = if flags & BRIDGE != 0 {
                    src.small()? as f32 * 0.025
                } else {
                    0.034 + 0.009 * rank as f32
                };
                if x.unsigned_abs() > 3_000_000 || north.unsigned_abs() > 3_000_000 || deck > 70. {
                    return Err(Error::BadGraph);
                }
                let p = Position {
                    x: x as f32 * 0.05,
                    n: north as f32 * 0.05,
                    deck,
                };
                if j > 0 {
                    let a = state.points.last().unwrap().p;
                    let length = a.distance(p);
                    if !(0.02..10000.).contains(&length) {
                        return Err(Error::BadGraph);
                    }
                    s += length;
                    // Bound the distance to an indexed sample, even on a
                    // kilometre-long rural straight with no intermediate nodes.
                    let steps = (length / 145.).ceil() as usize;
                    for k in 1..steps {
                        state.index(a.offset(p, k as f32 / steps as f32), id as u32);
                    }
                }
                state.index(p, id as u32);
                state.points.push(Point { p, s });
            }
            for (direction, node) in nodes.iter().enumerate() {
                let arc = 2 * id + direction;
                state.next[arc] = state.head[*node as usize];
                state.head[*node as usize] = arc as u32;
                if flags & ONE != 0 {
                    break;
                }
            }
            state.roads.push(road);
        }
        for _ in 0..turns {
            let pair = (src.word()?, src.word()?);
            if pair.0.max(pair.1) as usize >= roads * 2 {
                return Err(Error::BadGraph);
            }
            state.forbidden.insert(pair);
        }
        if state.points.len() != points || !src.0.is_empty() {
            return Err(Error::BadGraph);
        }
        Ok(state)
    }

    fn index(&mut self, point: Position, road: u32) {
        let bucket = self.bins.entry(point.cell()).or_default();
        if bucket.last().copied() != Some(road) {
            bucket.push(road);
        }
    }

    fn road(&self, arc: u32) -> Road {
        self.roads[(arc / 2) as usize]
    }

    fn shape(&self, arc: u32) -> &[Point] {
        let road = self.road(arc);
        let first = road.start as usize;
        &self.points[first..first + road.count as usize]
    }

    fn length(&self, arc: u32) -> f32 {
        self.shape(arc).last().unwrap().s
    }

    fn at(&self, arc: u32, s: f32) -> Position {
        let shape = self.shape(arc);
        let s = if arc & 1 == 0 {
            s
        } else {
            shape.last().unwrap().s - s
        };
        let j = shape.partition_point(|p| p.s < s).clamp(1, shape.len() - 1);
        let (a, b) = (shape[j - 1], shape[j]);
        a.p.offset(b.p, ((s - a.s) / (b.s - a.s)).clamp(0., 1.))
    }

    fn direction(&self, arc: u32, incoming: bool) -> [f32; 2] {
        let s = self.length(arc);
        let (a, b) = if incoming {
            (self.at(arc, s - 8.), self.at(arc, s))
        } else {
            (self.at(arc, 0.), self.at(arc, 8.))
        };
        let len = a.distance(b).max(0.001);
        [(b.x - a.x) / len, (b.n - a.n) / len]
    }

    fn candidates(&self, p: Position, forward: Option<[f32; 2]>) -> Vec<Snap> {
        let start = forward.is_some();
        let radius = if start { 25. } else { MAX_DISTANCE };
        let span = ((radius + 74.) / CELL).ceil() as i32;
        let (x, n) = p.cell();
        let mut nearby = Vec::new();
        for i in x - span..=x + span {
            for j in n - span..=n + span {
                if let Some(ids) = self.bins.get(&(i, j)) {
                    nearby.extend_from_slice(ids);
                }
            }
        }
        nearby.sort_unstable();
        nearby.dedup();
        let mut result = Vec::new();
        for id in nearby {
            let arc = id * 2;
            let road = self.road(arc);
            let shape = self.shape(arc);
            let mut best = f32::INFINITY;
            let mut match_at = None;
            for pair in shape.windows(2) {
                let (a, b) = (pair[0], pair[1]);
                let (dx, dn, len) = (b.p.x - a.p.x, b.p.n - a.p.n, b.s - a.s);
                let t = (((p.x - a.p.x) * dx + (p.n - a.p.n) * dn) / (len * len)).clamp(0., 1.);
                let hit = a.p.offset(b.p, t);
                let d = p.distance(hit);
                if d > radius {
                    continue;
                }
                // An unknown target level favours an ordinary surface road.
                // With a known level, exclude other decks at the same x/n.
                let height_penalty = if p.deck.is_nan() {
                    (hit.deck - 0.32).clamp(0., 3.) * 1.65
                } else {
                    let difference = (hit.deck - p.deck).abs();
                    if difference > if start { 1.34 } else { 2.1 } {
                        continue;
                    }
                    difference * 2.75
                };
                let margin = road.width() * 0.5;
                let overhang = if t <= 0. || t >= 1. {
                    (((p.x - hit.x) * dx + (p.n - hit.n) * dn) / len).abs()
                } else {
                    0.
                };
                let score = height_penalty
                    + d * if start { 0.12 } else { 0.24 }
                    + (d - margin).max(0.)
                    + overhang.min(margin) * 0.5;
                if score < best {
                    let heading =
                        forward.map_or(1., |v| ((v[0] * dx + v[1] * dn) / len).clamp(-1., 1.));
                    best = score;
                    match_at = Some((a.s + t * len, d, heading));
                }
            }
            if let Some((s, d, heading)) = match_at {
                for rev in 0..=u32::from(road.flags & ONE == 0) {
                    let s = if rev == 0 {
                        s
                    } else {
                        shape.last().unwrap().s - s
                    };
                    let heading = if rev == 0 || !start {
                        heading
                    } else {
                        -heading
                    };
                    let score = best + (1. - heading) * 1.92;
                    result.push(Snap {
                        arc: arc + rev,
                        s,
                        d,
                        heading,
                        score,
                    });
                }
            }
        }
        result.sort_unstable_by(|a, b| a.score.total_cmp(&b.score).then(a.arc.cmp(&b.arc)));
        if let Some(first) = result.first() {
            let limit = first.score + if start { 3.2 } else { 210. };
            let on_road = first.d <= self.road(first.arc).width() * 0.5 + 1.5;
            let aligned = first.heading > -0.28;
            result.retain(|s| {
                if s.score > limit {
                    return false;
                }
                if !start {
                    return true;
                }
                // Never route across a divider to a parallel carriageway
                // just to avoid driving round the next block.
                (!on_road || s.d <= self.road(s.arc).width() * 0.5 + 1.6)
                    && (!aligned || s.heading >= -0.38)
            });
            result.truncate(if start { 5 } else { 240 });
        }
        result
    }

    // Positive turns go clockwise in game space, i.e. towards the right.
    fn angle(&self, a: u32, b: u32) -> f32 {
        let [x, n] = self.direction(a, true);
        let [u, v] = self.direction(b, false);
        (n * u - x * v).atan2(x * u + n * v).to_degrees()
    }

    fn turn_cost(&self, a: u32, b: u32) -> Option<f32> {
        if self.forbidden.contains(&(a, b)) {
            return None;
        }
        let incoming = self.road(a);
        let outgoing = self.road(b);
        // A raw link reversal would require crossing the centreline with
        // no space for the car's turning circle. Use a mapped crossover or
        // a block loop instead. This also excludes synthetic split nodes.
        if b == (a ^ 1) {
            return None;
        }
        let turn = self.angle(a, b);
        let angle = turn.abs();
        if angle > 158. {
            let main = incoming.rank().max(outgoing.rank()) >= 8;
            if main {
                return None;
            }
            return Some(250.);
        }
        let delay = if angle < 22. {
            0.
        } else if angle < 48. {
            9.
        } else if turn > 0. {
            22.
        } else {
            36.
        };
        let slow_entry = if incoming.flags & LOCAL == 0 && outgoing.flags & LOCAL != 0 {
            190.
        } else {
            0.
        };
        let change = if incoming.name != 0 && outgoing.name != 0 && incoming.name != outgoing.name {
            6.
        } else {
            0.
        };
        Some(delay + slow_entry + change)
    }

    /// A* states are directed links. This lets two paths entering the same
    /// junction from different arms have different legal turns. Both ends
    /// can fall *inside* a link. In particular, a point behind the car on a
    /// one-way street can be reached after driving around a complete block.
    pub fn route(
        &self,
        a: Position,
        heading: [f32; 2],
        b: Position,
    ) -> Result<Vec<[f32; 8]>, Error> {
        if [a.x, a.n, b.x, b.n]
            .iter()
            .any(|p| !p.is_finite() || p.abs() > 151000.)
            || !a.deck.is_finite()
            || b.deck.is_infinite()
            || !heading.iter().all(|v| v.is_finite())
        {
            return Err(Error::BadInput);
        }
        let start = self.candidates(a, Some(heading));
        let destinations = self.candidates(b, None);
        if start.is_empty() {
            return Err(Error::OffRoad);
        }
        if destinations.is_empty() {
            return Err(Error::NoDestination);
        }
        let nearby = destinations
            .partition_point(|snap| snap.score <= destinations[0].score + 7.5)
            .min(10);
        let (finish, alternatives) = destinations.split_at(nearby);
        let mut dist = vec![f32::INFINITY; self.next.len()];
        let mut prev = vec![NONE; self.next.len()];
        let mut queue = BinaryHeap::new();
        let mut result = None;
        let mut bound = f32::INFINITY;
        // Use a virtual source to handle the partial initial links and an
        // explicit virtual goal to handle a final link that is also a start.
        // All terminal snap costs dominate the remaining straight-line gap.
        for root in &start {
            let arc = root.arc;
            let unit = self.road(arc).unit_cost;
            let initial = root.d + 75. * root.score;
            for goal in finish {
                if arc != goal.arc || goal.s < root.s - 5.5 {
                    continue;
                }
                let candidate =
                    initial + (goal.s - root.s).max(0.) * unit + goal.d + 65. * goal.score;
                if candidate < bound {
                    bound = candidate;
                    result = Some((NONE, *goal));
                }
            }
            let length = self.length(arc);
            let cost = initial + (length - root.s) * unit;
            if cost < dist[arc as usize] {
                dist[arc as usize] = cost;
                let h = self.at(arc, length).distance(b);
                queue.push(State {
                    arc,
                    cost,
                    bound: cost + h,
                });
            }
        }
        while let Some(state) = queue.pop() {
            if state.bound >= bound {
                break;
            }
            let arc = state.arc;
            if state.cost > dist[arc as usize] {
                continue;
            }
            let node = self.road(arc).end(arc);
            let mut next = self.head[node];
            while next != NONE {
                let turn = next;
                next = self.next[turn as usize];
                let Some(delay) = self.turn_cost(arc, turn) else {
                    continue;
                };
                let initial = state.cost + delay;
                let unit = self.road(turn).unit_cost;
                for goal in finish {
                    if goal.arc != turn {
                        continue;
                    }
                    let candidate = initial + goal.s * unit + goal.d + 65. * goal.score;
                    if candidate < bound {
                        bound = candidate;
                        result = Some((arc, *goal));
                    }
                }
                let length = self.length(turn);
                let cost = initial + length * unit;
                let idx = turn as usize;
                if cost >= dist[idx] {
                    continue;
                }
                let estimate = cost + self.at(turn, length).distance(b);
                if estimate >= bound {
                    continue;
                }
                dist[idx] = cost;
                prev[idx] = arc;
                queue.push(State {
                    arc: turn,
                    cost,
                    bound: estimate,
                });
            }
        }
        // If the strict goal is cut off (e.g. an unmodelled tunnel), the
        // unbounded search has already settled every reachable link. Pick
        // a nearby reachable endpoint from that same search. Do not hide
        // an unreachable short trip by reporting the start as its end.
        if result.is_none() {
            let max_gap = (a.distance(b) * 0.47).clamp(9., 168.);
            for &goal in alternatives {
                let arc = goal.arc as usize;
                if !dist[arc].is_finite()
                    || goal.d > max_gap
                    || (prev[arc] == NONE
                        && start
                            .iter()
                            .any(|s| s.arc == goal.arc && s.s > goal.s + 5.5))
                {
                    continue;
                }
                let remaining = self.length(goal.arc) - goal.s;
                let cost =
                    dist[arc] - remaining * self.road(goal.arc).unit_cost + 850. * goal.score;
                if cost < bound {
                    bound = cost;
                    result = Some((prev[arc], goal));
                }
            }
        }
        let Some((mut arc, goal)) = result else {
            return Err(Error::Disconnected);
        };
        let mut path = vec![goal.arc];
        while arc != NONE {
            path.push(arc);
            arc = prev[arc as usize];
        }
        path.reverse();
        let root = start
            .iter()
            .find(|r| r.arc == path[0])
            .ok_or(Error::BadGraph)?;
        Ok(self.samples(&path, *root, goal))
    }

    /// Worker ABI rows: x, north, deck above terrain, station in metres,
    /// flags + 256 * lane count, full road width, road name, signed turn.
    /// Coincident rows at node boundaries keep both incoming and outgoing
    /// lane widths, which the view uses to draw a continuous lane transition.
    fn samples(&self, path: &[u32], root: Snap, goal: Snap) -> Vec<[f32; 8]> {
        let mut out = Vec::new();
        let mut travelled = 0.;
        for (i, &arc) in path.iter().enumerate() {
            let road = self.road(arc);
            let length = self.length(arc);
            let from = if i == 0 { root.s } else { 0. };
            let to = if i + 1 == path.len() {
                goal.s.max(from)
            } else {
                length
            };
            let angle = if i > 0 {
                self.angle(path[i - 1], arc)
            } else if root.heading < -0.5 {
                180.
            } else {
                0.
            };
            let mut push = |p: Position, s: f32, angle: f32| {
                out.push([
                    p.x,
                    p.n,
                    p.deck,
                    travelled + (s - from),
                    (u16::from(road.flags) + 256 * u16::from(road.lanes)) as f32,
                    road.width(),
                    road.name as f32,
                    angle,
                ]);
            };
            push(self.at(arc, from), from, angle);
            let shape = self.shape(arc);
            for k in 1..shape.len() - 1 {
                let (p, s) = if arc & 1 == 0 {
                    (shape[k].p, shape[k].s)
                } else {
                    let v = shape[shape.len() - 1 - k];
                    (v.p, length - v.s)
                };
                if s > from + 0.02 && s < to - 0.02 {
                    push(p, s, 0.);
                }
            }
            push(self.at(arc, to), to, 0.);
            travelled += to - from;
        }
        out
    }
}

#[cfg(target_arch = "wasm32")]
mod abi {
    use super::*;
    use std::cell::RefCell;
    #[derive(Default)]
    struct Engine {
        raw: Vec<u8>,
        graph: Option<Network>,
        path: Vec<[f32; 8]>,
        map_block: Vec<u32>,
    }
    thread_local! {
        static ENGINE: RefCell<Engine> = RefCell::new(Engine::default());
    }

    #[unsafe(no_mangle)]
    pub extern "C" fn cd_nav_reserve(size: usize) -> *mut u8 {
        if !(24..=32_000_000).contains(&size) {
            return std::ptr::null_mut();
        }
        ENGINE.with_borrow_mut(|s| {
            s.raw.resize(size, 0);
            s.raw.as_mut_ptr()
        })
    }

    #[unsafe(no_mangle)]
    pub extern "C" fn cd_nav_install() -> i32 {
        ENGINE.with_borrow_mut(|s| {
            let raw = std::mem::take(&mut s.raw);
            match Network::decode(&raw) {
                Err(e) => e as i32,
                Ok(graph) => {
                    let n = graph.roads.len() as i32;
                    s.graph = Some(graph);
                    n
                }
            }
        })
    }

    #[unsafe(no_mangle)]
    pub extern "C" fn cd_nav_map(first: usize) -> *const u32 {
        // 1024 links at a time. Reuse this small transfer buffer instead
        // of keeping a second city-wide map inside WebAssembly memory.
        ENGINE.with_borrow_mut(|s| {
            let Some(graph) = s.graph.as_ref() else {
                return std::ptr::null();
            };
            let buf = &mut s.map_block;
            buf.clear();
            for road in graph.roads.iter().skip(first).take(1024) {
                buf.push(
                    (u32::from(road.count) << 16)
                        | (u32::from(road.width) << 8)
                        | u32::from(road.flags),
                );
                let a = road.start as usize;
                for p in &graph.points[a..a + usize::from(road.count)] {
                    buf.extend([p.p.x.to_bits(), p.p.n.to_bits(), p.p.deck.to_bits()]);
                }
            }
            buf.as_ptr()
        })
    }

    #[unsafe(no_mangle)]
    pub extern "C" fn cd_nav_query(
        x: f32,
        n: f32,
        deck: f32,
        u: f32,
        v: f32,
        tx: f32,
        tn: f32,
        td: f32,
    ) -> i32 {
        ENGINE.with_borrow_mut(|s| {
            let Some(graph) = s.graph.as_ref() else {
                return Error::BadGraph as i32;
            };
            match graph.route(
                Position { x, n, deck },
                [u, v],
                Position {
                    x: tx,
                    n: tn,
                    deck: td,
                },
            ) {
                Err(e) => e as i32,
                Ok(rows) => {
                    s.path = rows;
                    s.path.len() as i32
                }
            }
        })
    }

    #[unsafe(no_mangle)]
    pub extern "C" fn cd_nav_data() -> *const f32 {
        ENGINE.with_borrow(|s| s.path.as_ptr().cast())
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    fn delta(raw: &mut Vec<u8>, d: i32) {
        let mut q = ((d << 1) ^ (d >> 31)) as u32;
        while q >= 128 {
            raw.push((q & 127) as u8 | 128);
            q >>= 7;
        }
        raw.push(q as u8);
    }

    fn build(nodes: &[(i32, i32)], links: &[(usize, usize, u8)], banned: &[(u32, u32)]) -> Network {
        let mut raw = b"CDR1".to_vec();
        for value in [nodes.len(), links.len(), links.len() * 2, 1, banned.len()] {
            raw.extend((value as u32).to_le_bytes());
        }
        raw.extend([0u8; 2]);
        let mut prev = (0, 0);
        for &(a, b, flags) in links {
            raw.extend((a as u32).to_le_bytes());
            raw.extend((b as u32).to_le_bytes());
            raw.extend([0, 0, 5 | flags, 36, 2, 40, 2, 0]);
            for id in [a, b] {
                let p = nodes[id];
                delta(&mut raw, 20 * (p.0 - prev.0));
                delta(&mut raw, 20 * (p.1 - prev.1));
                prev = p;
                if flags & BRIDGE != 0 {
                    raw.extend(240u16.to_le_bytes());
                }
            }
        }
        for &(a, b) in banned {
            raw.extend(a.to_le_bytes());
            raw.extend(b.to_le_bytes());
        }
        Network::decode(&raw).unwrap()
    }
    fn p(x: f32, n: f32) -> Position {
        Position { x, n, deck: 0.08 }
    }
    #[test]
    fn one_way_same_link_behind_requires_the_block() {
        let map = build(
            &[(0, 0), (100, 0), (100, -100), (0, -100)],
            &[(0, 1, ONE), (1, 2, ONE), (2, 3, ONE), (3, 0, ONE)],
            &[],
        );
        let rows = map.route(p(77., 0.), [1., 0.], p(27., 0.)).unwrap();
        assert!((rows.last().unwrap()[3] - 350.).abs() < 0.002);
        assert_eq!(rows.len(), 10);
        assert!(rows.windows(2).all(|v| v[1][3] >= v[0][3]));
        assert!(rows.iter().filter(|r| r[7] > 80.).count() == 4);
        let near = map.route(p(77., 0.), [1., 0.], p(73., 0.)).unwrap();
        assert_eq!(near.last().unwrap()[3], 0.);
    }

    #[test]
    fn no_instant_reverse_on_a_two_way_link() {
        // A wide, straight road split at a junction still cannot supply
        // an instantaneous change of heading for the vehicle physics.
        let map = build(
            &[(0, 0), (100, 0), (100, -100), (0, -100)],
            &[(0, 1, 0), (1, 2, ONE), (2, 3, ONE), (3, 0, ONE)],
            &[],
        );
        assert_eq!(map.turn_cost(0, 1), None);
        let behind = map.route(p(77., 0.), [1., 0.], p(27., 0.)).unwrap();
        assert!((behind.last().unwrap()[3] - 350.).abs() < 0.002);
        assert!(behind.iter().all(|step| step[7].abs() < 91.));
    }

    #[test]
    fn forbidden_turn_depends_on_entry_arm() {
        let nodes = [(0, 0), (100, 0), (100, 100), (200, 0), (200, -100)];
        let links = [
            (0, 1, ONE),
            (1, 2, ONE),
            (1, 3, ONE),
            (3, 4, ONE),
            (4, 1, ONE),
        ];
        let normal = build(&nodes, &links, &[]);
        let restricted = build(&nodes, &links, &[(0, 2)]);
        let a = p(30., 0.);
        let b = p(100., 85.);
        let short = normal.route(a, [1., 0.], b).unwrap();
        let long = restricted.route(a, [1., 0.], b).unwrap();
        assert_eq!(short.last().unwrap()[3], 155.);
        assert!(long.last().unwrap()[3] > 490.);
        assert_eq!(long[2][7], 0.);
        assert!(short[2][7] < -89.);
    }

    #[test]
    fn no_jump_between_crossing_decks() {
        let map = build(
            &[(-100, 0), (100, 0), (0, -100), (0, 100)],
            &[(0, 1, 0), (2, 3, BRIDGE)],
            &[],
        );
        let top = Position {
            deck: 6.,
            ..p(0., 80.)
        };
        let bottom = map.route(p(-78., 0.), [1., 0.], top);
        assert_eq!(bottom, Err(Error::Disconnected));
        let origin = Position {
            deck: 6.,
            ..p(0., -10.)
        };
        let route = map.route(origin, [0., 1.], top).unwrap();
        assert!(route.iter().all(|r| (r[2] - 6.).abs() < 0.01));
        assert!((route.last().unwrap()[3] - 90.).abs() < 0.01);
    }

    #[test]
    fn fallback_stays_on_reachable_network() {
        let map = build(
            &[(0, 0), (1000, 0), (200, 46), (800, 46)],
            &[(0, 1, 0), (2, 3, 0)],
            &[],
        );
        let near = map.route(p(250., 0.), [1., 0.], p(262., 46.));
        assert_eq!(near, Err(Error::Disconnected));
        let far = map.route(p(20., 0.), [1., 0.], p(600., 46.)).unwrap();
        let end = far.last().unwrap();
        assert_eq!(end[1], 0.);
        assert!((end[0] - 600.).abs() < 0.01);
    }

    #[test]
    fn missing_or_invalid_inputs_are_rejected() {
        assert!(Network::decode(b"CDR1").is_err());
        let map = build(&[(0, 0), (100, 0)], &[(0, 1, 0)], &[]);
        assert_eq!(
            map.route(p(f32::NAN, 0.), [1., 0.], p(12., 0.)),
            Err(Error::BadInput)
        );
        assert_eq!(
            map.route(p(80., 80.), [1., 0.], p(12., 0.)),
            Err(Error::OffRoad)
        );
        assert_eq!(
            map.route(p(10., 0.), [1., 0.], p(780., 790.)),
            Err(Error::NoDestination)
        );
    }
}

//! A conservative merge at the end of a broad two-way street. The source
//! road must end on an existing near-side lane. This never connects a gap
//! in a bridge, a divided road or a street with a through continuation.

use super::{Body, CAUTION, Car, Fixture, Lane, Plan, Point, YIELD};

const RADIUS: f64 = 5.58;
const POSES: usize = 32;
const OVERLAP: f64 = 5.5;

pub(super) struct Candidate {
    lane: Lane,
    poses: Box<[[f64; 7]; POSES]>,
    blocked: bool,
}

impl Candidate {
    fn new(lane: Lane) -> Self {
        let turn = lane.turn.unwrap();
        let lo = turn.entry - 2.25;
        let hi = turn.hand_off + 1.65;
        let poses = Box::new(std::array::from_fn(|i| {
            let s = lo + (hi - lo) * i as f64 / (POSES - 1) as f64;
            let (car, grade) = lane.pose(s, 0., 0.);
            [car.p.x, car.p.y, car.p.z, car.u, car.v, grade, car.p.bank]
        }));
        Self {
            lane,
            poses,
            blocked: false,
        }
    }
    pub fn samples(&self) -> &[[f64; 7]] {
        &self.poses[..]
    }

    // The inside rear corner and the outside front corner sweep different
    // paths. A single projection onto either of the straight roads misses
    // cars parked diagonally in the corner.
    pub fn obstacle(&mut self, b: Body) {
        if self.blocked || self.lane.turn.unwrap().apex.distance(b.p) > 22. + b.a {
            return;
        }
        self.blocked = self.poses.iter().any(|&[x, y, z, u, v, ..]| {
            let car = Body {
                p: Point {
                    x,
                    y,
                    z,
                    ..Point::default()
                },
                u,
                v,
                a: 2.41,
                b: 1.11,
                ..Body::default()
            };
            car.overlaps(b, 0.44)
        });
    }
    pub fn accept(mut self, index: usize, lanes: &mut [Lane], lamps: &[Fixture]) -> bool {
        let turn = self.lane.turn.unwrap();
        if self.blocked
            || !turn.can_merge(lanes)
            || lamps
                .iter()
                .any(|l| l.at.distance(turn.apex) < 54. && (turn.apex.y - l.at.y).abs() < 2.8)
        {
            return false;
        }
        let previous = &mut lanes[index];
        previous.blocks.retain(|(s, _)| *s < turn.entry);
        self.lane.blocks = std::mem::take(&mut previous.blocks);
        self.lane.seeds = std::mem::take(&mut previous.seeds);
        *previous = self.lane;
        true
    }
}

#[derive(Clone, Copy, Debug)]
pub(super) struct Turn {
    pub to: usize,
    pub entry: f64,
    pub apex: Point,
    pub hand_off: f64,
    pub join: f64,
}

fn cubic(a: Point, b: Point, c: Point, d: Point, t: f64) -> Point {
    let x = a.mix(b, t);
    let y = b.mix(c, t);
    let z = c.mix(d, t);
    x.mix(y, t).mix(y.mix(z, t), t)
}

fn candidate(inbound: &Lane, outbound: &Lane) -> Option<(f64, f64)> {
    let end = inbound.point(inbound.length);
    if !inbound.outer || !outbound.outer || end.cut > -1.5 {
        return None;
    }
    let a = inbound.point(inbound.length - 6.);
    let dx = (end.x - a.x) / 6.;
    let dz = (end.z - a.z) / 6.;
    let p = outbound.project(end, 3.12)?;
    let cross = dx * p.v - dz * p.u;
    if cross < 0.992 || p.s < 47. || p.s > outbound.length - 89. || p.p.cut > -1.4 {
        return None;
    }
    let back = ((end.x - p.p.x) * p.v - (end.z - p.p.z) * p.u) / cross;
    if !(1.76..3.11).contains(&back) {
        return None;
    }
    let center = inbound.point(inbound.length - back);
    let q = outbound.project(center, 0.13)?;
    if (center.y - q.p.y).abs() > 0.1 {
        return None;
    }
    // Both faces of the turn must be nearly level, straight and supported
    // for at least a car length after the wheels have left the bend.
    let entry = inbound.length - back - RADIUS;
    let start = inbound.point(entry);
    let finish = outbound.point(q.s + RADIUS);
    if (start.y - finish.y).abs() > 0.23
        || (center.x - start.x) * dx + (center.z - start.z) * dz < RADIUS - 0.04
        || (finish.x - center.x) * q.u + (finish.z - center.z) * q.v < RADIUS - 0.04
    {
        return None;
    }
    Some((entry, q.s + RADIUS))
}

pub(super) fn candidates(lanes: &[Lane]) -> Vec<Option<Candidate>> {
    let mut result: Vec<_> = lanes.iter().map(|_| None).collect();
    let mut possible = Vec::new();
    for (i, lane) in lanes.iter().enumerate() {
        if !lane.outer {
            continue;
        }
        let mut targets = lanes.iter().enumerate().filter_map(|(j, out)| {
            if i == j {
                return None;
            }
            candidate(lane, out).map(|(entry, to)| (i, j, entry, to))
        });
        if let (Some(turn), None) = (targets.next(), targets.next()) {
            possible.push(turn)
        }
    }
    for &(i, j, entry, to) in &possible {
        if possible
            .iter()
            .any(|q| q.0 == j || q.1 == i || (q.0 != i && q.1 == j && (q.3 - to).abs() < 48.))
        {
            continue;
        }
        let a = lanes[i].point(entry);
        let b = lanes[i].point(entry + RADIUS * 0.552285);
        let c = lanes[j].point(to - RADIUS * 0.552285);
        let d = lanes[j].point(to);
        let apex = lanes[j].point(to - RADIUS);
        let mut ext = Vec::with_capacity(21);
        for step in 1..=10 {
            ext.push(cubic(a, b, c, d, step as f64 / 10.));
        }
        let stop = to + OVERLAP;
        // Duplicate the narrow overlap for axle orientation only. The car
        // changes lanes at the exact shared knot; no ID or speed is reset.
        for k in &lanes[j].nodes {
            if k.s > to + 0.04 && k.s < stop - 0.04 {
                ext.push(k.p)
            }
        }
        ext.push(lanes[j].point(stop));
        let joining = ext.len();
        for k in &lanes[j].nodes {
            if k.s > stop + 0.04 && k.s < stop + 28. {
                ext.push(k.p)
            }
        }
        let mut lane = lanes[i].clone();
        lane.nodes.retain(|k| k.s < entry - 0.03);
        lane.length = lane.nodes.last().unwrap().s;
        lane.push(a);
        for (k, p) in ext.into_iter().enumerate() {
            lane.push(p);
            if k + 1 == joining {
                lane.turn = Some(Turn {
                    entry,
                    to: j,
                    hand_off: lane.length,
                    join: stop,
                    apex,
                });
            }
        }
        result[i] = Some(Candidate::new(lane));
    }
    result
}

impl Turn {
    pub fn can_merge(self, lanes: &[Lane]) -> bool {
        let target = &lanes[self.to];
        target.room(self.join - 13.) > 68. && target.turn.is_none()
    }

    pub fn guide(self, car: &Car, lanes: &[Lane], user: Body, others: &[Car], plan: &mut Plan) {
        let gap = self.entry - car.s - car.body.a;
        if gap > 45. {
            return;
        }
        // Limit lateral acceleration before steering. Do not enter a merge
        // while another car, a player, or a queue occupies the receiving lane.
        let v = 3.6 + (4.25 * gap.max(0.) + 13.).sqrt() - 13_f64.sqrt();
        plan.slow(v, CAUTION);
        if gap < -0.03 {
            return;
        }
        let outbound = &lanes[self.to];
        let ahead = |s: f64, speed: f64, extent: f64| {
            let d = self.join - s;
            d > -extent - 4.5 && d < 15. + extent + speed.max(0.) * 4.65
        };
        let busy = others.iter().any(|b| {
            b.lane == self.to
                && ahead(b.s, b.speed, b.body.a)
                && !(car.requesting_gap
                    && b.leaving_gap
                    && self.stop_room(b) > 1.6 + b.speed.powi(2) / 5.8)
        });
        let waiting = outbound.project(user.p, 4.).is_some_and(|p| {
            p.ds < 1.55 + user.hood(-p.v, p.u)
                && ahead(p.s, p.u * user.vx + p.v * user.vz, user.hood(p.u, p.v))
        });
        if busy || waiting || !self.can_merge(lanes) {
            plan.limit(gap, 0., 1.25, YIELD)
        }
    }
    pub fn committed(self, car: &Car) -> bool {
        car.s + car.body.a > self.entry + 0.025 && car.s < self.hand_off
    }
    fn stop_room(self, car: &Car) -> f64 {
        self.join - OVERLAP - RADIUS - 5.2 - car.s - car.body.a
    }
    // A stopped driver can ask one approaching car to leave a gap. Never
    // ask a driver already in the junction to stop, or reserve space behind
    // a pedestrian, a queue, or a vehicle occupying the receiving lane.
    pub fn request(
        self,
        car: &Car,
        lane: &Lane,
        user: Body,
        people: &[Body],
        others: &[Car],
    ) -> bool {
        let gap = self.entry - car.s - car.body.a;
        if !(-0.04..2.1).contains(&gap) || (!car.requesting_gap && car.still < 3.6) {
            return false;
        }
        let obstacle = |p: Body| {
            lane.project(p.p, 5.).is_some_and(|k| {
                k.s >= self.entry - 1.
                    && k.s < self.hand_off + 10.
                    && k.ds < p.hood(-k.v, k.u) + 1.75
            })
        };
        !obstacle(user)
            && !people.iter().any(|p| obstacle(*p))
            && !others.iter().any(|b| {
                b.lane == self.to && b.s > self.join - 16. && b.s < self.join + 8. && b.speed < 1.
            })
    }
    pub fn leave_space(self, through: &Car, inbound: &Car, plan: &mut Plan) {
        let room = self.stop_room(through);
        if through.s > self.join - OVERLAP - RADIUS {
            return;
        }
        let safe =
            through.leaving_gap || room > 2.3 + 0.83 * through.speed + through.speed.powi(2) / 5.;
        if self.committed(inbound) || (inbound.requesting_gap && safe) {
            plan.leave_gap = true;
            plan.limit(room, 0., 2.1, YIELD);
        }
    }
}

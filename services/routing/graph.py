"""Shortest loopless routes on class-legal SUMO movements."""

import heapq
import json
import math
from collections import defaultdict
from itertools import count, pairwise

import sumolib

from scripts.prepare_network import sha256
from services.simulation.demand import CLASS_BY_TYPE, source_way


class RouteGraph:
    def __init__(self, network, guards, version, expected_sha=None):
        self.sha = sha256(network)
        if expected_sha and self.sha != expected_sha:
            raise ValueError("graph_hash_mismatch")
        self.version = version
        self.guard_sha = sha256(guards)
        self.guards = json.loads(guards.read_text(encoding="utf-8"))["restrictions"]
        net = sumolib.net.readNet(str(network), withInternal=True)
        self.edges = {
            e.getID(): e
            for e in net.getEdges(withInternal=False)
            if any(e.allows(k) for k in CLASS_BY_TYPE.values())
        }
        self.positions = {key: e.getToNode().getCoord() for key, e in self.edges.items()}
        self.ways = {key: source_way(e) for key, e in self.edges.items()}
        self.length = {key: float(e.getLength()) for key, e in self.edges.items()}
        self.speed = {key: float(e.getSpeed()) for key, e in self.edges.items()}
        if not all(
            math.isfinite(x) and x > 0 for x in [*self.length.values(), *self.speed.values()]
        ):
            raise ValueError("invalid_graph_length_or_speed")
        self.pair_bans = defaultdict(set)
        self.via_bans = set()
        for rule in self.guards:
            if rule["via_node"]:
                self.pair_bans[rule["via_node"]].add((rule["from_way"], rule["to_way"]))
            else:
                self.via_bans.add((rule["from_way"], *rule["via_ways"], rule["to_way"]))
        self.prefixes = {p[:i] for p in self.via_bans for i in range(1, len(p))}
        self.keep = max(map(len, self.prefixes), default=0)
        self.legal = {}
        self.moves = {}
        for cls in CLASS_BY_TYPE.values():
            allowed = {k for k, e in self.edges.items() if e.allows(cls)}
            self.legal[cls] = allowed
            links = {}
            for key in allowed:
                e = self.edges[key]
                for nxt, connections in e.getAllowedOutgoing(cls).items():
                    target = nxt.getID()
                    if (
                        target not in allowed
                        or (self.ways[key], self.ways[target])
                        in self.pair_bans[e.getToNode().getID()]
                    ):
                        continue
                    usable = []
                    for link in connections:
                        via = link.getViaLaneID()
                        if (
                            link.getFromLane().allows(cls)
                            and link.getToLane().allows(cls)
                            and (not via or net.getLane(via).allows(cls))
                        ):
                            usable.append(
                                (link.getFromLane().getID(), link.getToLane().getID(), via)
                            )
                    if usable:
                        links[key, target] = tuple(sorted(usable))
            forward = defaultdict(list)
            for key, target in sorted(links):
                forward[key].append(target)
            self.moves[cls] = (forward, links)
        self.metric_scale = self._distance_scale()

    def _distance_scale(self):
        data = []
        for key, e in self.edges.items():
            straight = math.dist(e.getFromNode().getCoord(), e.getToNode().getCoord())
            if straight > 0:
                data.append(self.length[key] / straight)
        return min(data, default=0)

    def advance(self, suffix, last, edge):
        if not self.keep or self.ways[edge] == last:
            return suffix
        candidate = (*suffix, self.ways[edge])
        if candidate in self.via_bans or any(candidate[-len(p) :] == p for p in self.via_bans):
            return None
        return next(
            (
                candidate[-n:]
                for n in range(min(self.keep, len(candidate)), 0, -1)
                if candidate[-n:] in self.prefixes
            ),
            (),
        )

    def validate(self, path, cls, closed=frozenset(), current_lane=None):
        if not path or len(path) != len(set(path)):
            return "route_empty_or_loop"
        if cls not in self.legal or any(key not in self.legal[cls] for key in path):
            return "edge_or_class_not_allowed"
        if any(key in closed for key in path):
            return "closed_edge"
        _, links = self.moves[cls]
        suffix = self.advance((), None, path[0])
        for i, (a, b) in enumerate(pairwise(path)):
            options = links.get((a, b), ())
            if not options or (
                i == 0 and current_lane and all(x[0] != current_lane for x in options)
            ):
                return "illegal_turn_or_current_lane"
            suffix = self.advance(suffix, self.ways[a], b)
            if suffix is None:
                return "via_way_restriction"
        return None

    def shortest(
        self,
        start,
        end,
        cls,
        cost,
        *,
        closed=frozenset(),
        prefix=(),
        banned=frozenset(),
        lane=None,
        heuristic=None,
        budget=60000,
    ):
        """A* with optional admissible edge-end heuristic; zero heuristic gives Dijkstra."""
        if (
            start not in self.legal[cls]
            or end not in self.legal[cls]
            or start in closed
            or end in closed
        ):
            return None
        forward, links = self.moves[cls]
        prefix = (*prefix, start)
        suffix = ()
        previous = None
        for key in prefix:
            suffix = self.advance(suffix, previous, key)
            if suffix is None:
                return None
            previous = self.ways[key]
        h = heuristic or (lambda _: 0)
        ticket = count()
        queue = [(cost(start) + h(start), cost(start), next(ticket), (start,), suffix)]
        best = {}
        for _ in range(budget):
            if not queue:
                return None
            _, price, _, tail, match = heapq.heappop(queue)
            here = tail[-1]
            state = (here, match)
            if price >= best.get(state, math.inf):
                continue
            best[state] = price
            if here == end:
                return (*prefix[:-1], *tail)
            for nxt in forward.get(here, ()):
                if nxt in closed or nxt in prefix or (here, nxt) in banned:
                    continue
                if (
                    here == start
                    and not prefix[:-1]
                    and lane
                    and all(a != lane for a, _, _ in links[here, nxt])
                ):
                    continue
                after = self.advance(match, self.ways[here], nxt)
                if after is None:
                    continue
                step = cost(nxt)
                if not math.isfinite(step) or step < 0:
                    raise ValueError("invalid_edge_cost")
                heapq.heappush(
                    queue, (price + step + h(nxt), price + step, next(ticket), (*tail, nxt), after)
                )
        raise RuntimeError("search_budget_exhausted")

    def candidates(self, start, end, cls, costs, *, closed=frozenset(), lane=None, k=5, astar=True):
        """Yen spur search. Skip invalid paths and cap alternatives to a fixed budget."""
        if not 1 <= k <= 10:
            raise ValueError("invalid_candidate_limit")
        if any(not math.isfinite(cost) or cost < 0 for cost in costs.values()):
            raise ValueError("invalid_edge_cost")
        h = None
        if astar and end in self.positions:
            scale = min(costs[e] / self.length[e] for e in costs) * self.metric_scale

            def h(edge):
                return math.dist(self.positions[edge], self.positions[end]) * scale

        selected, staged, pending, valid = [], set(), [], []

        def find(origin, prefix=(), bans=frozenset()):
            return self.shortest(
                origin,
                end,
                cls,
                costs.__getitem__,
                closed=closed,
                prefix=prefix,
                banned=bans,
                lane=lane,
                heuristic=h,
            )

        first = find(start)
        if first:
            heapq.heappush(pending, (sum(costs[e] for e in first), first))
            staged.add(first)
        while pending and len(valid) < k and len(selected) < 4 * k:
            _, path = heapq.heappop(pending)
            selected.append(path)
            if self.validate(path, cls, closed, lane) is None:
                valid.append(path)
            if len(valid) == k:
                break
            for i in range(len(path) - 1):
                root = path[: i + 1]
                bans = frozenset(
                    (p[i], p[i + 1]) for p in selected if len(p) > i + 1 and p[: i + 1] == root
                )
                alternative = find(root[-1], root[:-1], bans)
                if alternative and alternative not in staged:
                    staged.add(alternative)
                    heapq.heappush(pending, (sum(costs[e] for e in alternative), alternative))
        return valid

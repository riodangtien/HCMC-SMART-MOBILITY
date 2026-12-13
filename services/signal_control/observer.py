"""Current TraCI readings and causal, closed-minute edge measurements."""

from dataclasses import dataclass, field
from math import isfinite

from traci import constants as tc

from services.signal_control.safety import Queue

LANE_VARS = (
    tc.LAST_STEP_VEHICLE_NUMBER,
    tc.LAST_STEP_VEHICLE_HALTING_NUMBER,
    tc.LAST_STEP_OCCUPANCY,
    tc.VAR_WAITING_TIME,
    tc.LAST_STEP_MEAN_SPEED,
    tc.LAST_STEP_VEHICLE_ID_LIST,
)
EDGE_VARS = (
    tc.LAST_STEP_VEHICLE_NUMBER,
    tc.LAST_STEP_MEAN_SPEED,
    tc.VAR_WAITING_TIME,
    tc.LAST_STEP_VEHICLE_ID_LIST,
)


def observed(values, var, convert=float):
    value = values.get(var)
    return (
        convert(value)
        if isinstance(value, (int, float)) and isfinite(value) and value >= 0
        else None
    )


@dataclass
class Minute:
    samples: int = 0
    seconds: int = 0
    distance_m: float = 0
    waiting_vehicle_s: float = 0
    entered: int = 0
    left: int = 0
    previous: set = field(default_factory=set)

    def append(self, values):
        number = observed(values, tc.LAST_STEP_VEHICLE_NUMBER, int)
        speed = observed(values, tc.LAST_STEP_MEAN_SPEED)
        wait = observed(values, tc.VAR_WAITING_TIME)
        car_ids = values.get(tc.LAST_STEP_VEHICLE_ID_LIST)
        if number is None or wait is None or car_ids is None or (number and speed is None):
            return
        ids = set(car_ids)
        self.samples += 1
        self.seconds += number
        self.distance_m += number * (speed or 0)
        # Edge waitingTime in meanData is time stopped, not accumulated lifetime waiting.
        self.entered += len(ids - self.previous)
        self.left += len(self.previous - ids)
        self.previous = ids

    def close(self, length):
        row = None
        if self.samples == 60 and self.seconds > 0:
            row = {
                "speed_mps": self.distance_m / self.seconds,
                "density_veh_km": self.seconds * 1000 / (60 * length),
                "vehicle_count_mean": self.seconds / 60,
                "entered_veh": self.entered,
                "left_veh": self.left,
                "waiting_vehicle_s": None,
            }
        self.samples = self.seconds = self.entered = self.left = 0
        self.distance_m = self.waiting_vehicle_s = 0
        return row


class TrafficStateObserver:
    def __init__(self, connection, gate, forecast_edges, edge_lengths):
        self.connection = connection
        self.gate = gate
        self.edge_lengths = edge_lengths
        self.minutes = {edge: Minute() for edge in forecast_edges}
        self.lanes = sorted(gate.incoming | gate.outgoing)
        self.lengths = {}
        self.detectors = {}
        available = set(connection.lanearea.getIDList())
        for idx in sorted(gate.movements):
            for row in gate.movements[idx]:
                self.detectors[row["from_lane"]] = tuple(
                    d for d in row["detectors"] if d in available
                )
        for lane in self.lanes:
            self.lengths[lane] = connection.lane.getLength(lane)
            connection.lane.subscribe(lane, LANE_VARS)
        for edge in self.minutes:
            connection.edge.subscribe(edge, EDGE_VARS)
        self.last_ids = {}
        self.flows = {lane: [0, 0] for lane in self.lanes}

    def tick(self, second):
        for lane in self.lanes:
            item = self.connection.lane.getSubscriptionResults(lane) or {}
            current = item.get(tc.LAST_STEP_VEHICLE_ID_LIST)
            if current is None:
                self.last_ids.pop(lane, None)
                continue
            ids = set(current)
            before = self.last_ids.get(lane, set())
            self.flows[lane][0] += len(ids - before)
            self.flows[lane][1] += len(before - ids)
            self.last_ids[lane] = ids
        for edge, minute in self.minutes.items():
            minute.append(self.connection.edge.getSubscriptionResults(edge) or {})
        if second and second % 60 == 0:
            return {
                edge: minute.close(self.edge_lengths[edge]) for edge, minute in self.minutes.items()
            }
        return None

    def observe(self):
        result = {}
        for lane in self.lanes:
            values = self.connection.lane.getSubscriptionResults(lane) or {}
            count = observed(values, tc.LAST_STEP_VEHICLE_NUMBER, int)
            speed = observed(values, tc.LAST_STEP_MEAN_SPEED) if count else None
            detectors = self.detectors.get(lane, ())
            jam = max(
                (self.connection.lanearea.getJamLengthVehicle(d) for d in detectors), default=None
            )
            queue_exists = count is not None
            result[lane] = Queue(
                count,
                observed(values, tc.LAST_STEP_VEHICLE_HALTING_NUMBER, int),
                jam if jam is not None and jam >= 0 else None,
                observed(values, tc.LAST_STEP_OCCUPANCY),
                observed(values, tc.VAR_WAITING_TIME),
                speed,
                count * 1000 / self.lengths[lane] if queue_exists else None,
                bool(detectors) and jam is not None and jam >= 0,
                *self.flows[lane] if queue_exists else (None, None),
            )
        return result

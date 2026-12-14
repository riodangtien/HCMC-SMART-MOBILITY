"""One SUMO owner, with independent signal observers and lane permission readback."""

import shutil
import subprocess
import time
from collections import Counter
from dataclasses import asdict, replace

import psutil
import traci
from sumolib.miscutils import getFreeSocketPort

from scripts.run_smoke import sumo_binary
from services.dpla.fsm import ABORT, LaneMachine, LaneSafetyGate
from services.dpla.policy import PRIORITY, Observation, PersonFlow, Predictor
from services.signal_control.controller import SignalController, append

HAZARDS = {
    "incident": "INCIDENT",
    "rain_flood": "RAIN_FLOOD",
    "construction": "CONSTRUCTION",
    "recovery_failure": "PERSISTENT_INCIDENT",
}
MESSAGES = {
    "ACTUAL_PERMISSIONS_MISMATCH": "Quyền làn quan sát được khác trạng thái đã xác nhận.",
    "ACTIVATION_TRIGGER_LOST": "Hủy chuẩn bị vì điều kiện kích hoạt thay đổi.",
    "ACTIVATION_WARNING_ELAPSED": "Đã đủ thời gian cảnh báo. Bắt đầu chờ làn trống.",
    "CAPACITY_UNKNOWN": "Chưa có công suất hợp lệ cho hành lang mô phỏng.",
    "CLEARING_TIMEOUT": "Hết thời gian chờ làn trống. Quyền làn giữ nguyên.",
    "CONSTRUCTION": "Tạm ngưng do tình huống thi công mô phỏng.",
    "DEACTIVATION_TRIGGER": "Điều kiện xem xét trả làn đã đạt. Bắt đầu cảnh báo.",
    "DETECTOR_MISSING": "Thiếu detector quan sát lưu lượng.",
    "ENTRY_MOVEMENT_NOT_RED": "Chưa thể đổi quyền khi đèn hướng vào làn chưa đỏ.",
    "FALLBACK": "Giữ quyền làn hiện tại, kiểm tra phục hồi.",
    "FORECAST_UNAVAILABLE": "Chưa có ước lượng H15 hợp lệ từ lịch nhu cầu tổng hợp.",
    "INCOMPATIBLE_VEHICLE": "Dừng mô phỏng khi thấy xe không tương thích với quyền đã xác nhận.",
    "INCIDENT": "Phát hiện tình huống sự cố mô phỏng.",
    "LANE_OR_CONNECTOR_OCCUPIED": "Làn hoặc đoạn nối vẫn có xe.",
    "OBSERVATION_STALE": "Quan sát quá hạn.",
    "PERSON_FLOW_UNAVAILABLE": "Chưa đủ mẫu số lưu lượng người.",
    "PERSON_RATIO_BELOW_TRIGGER": "Tỷ lệ người đủ điều kiện dưới ngưỡng nghiên cứu.",
    "RAIN_FLOOD": "Tạm ngưng do tình huống mưa ngập mô phỏng.",
    "RECOVERY_SAFE_REWARN": "Đã đủ điều kiện kiểm tra để bắt đầu lại cảnh báo trả làn.",
    "RECOVERY_TIMEOUT": "Dừng mô phỏng vì chưa phục hồi được trạng thái làn an toàn.",
    "RETURN_WARNING_ELAPSED": "Đủ thời gian cảnh báo trả làn, chờ làn và đoạn nối trống.",
    "SIGNAL_MISMATCH": "Quan sát tín hiệu không đủ điều kiện cho lệnh đổi quyền.",
    "TRIGGER_MET": "Các điều kiện dữ liệu cho phép đề xuất cảnh báo.",
    "V_C_BELOW_TRIGGER": "V/C ước lượng thấp hơn hoặc bằng ngưỡng kích hoạt.",
    "RETURN_CLEARING_TIMEOUT": "Dừng mô phỏng vì chưa xác minh được điều kiện trả làn.",
    "ACTIVATE": "Đề xuất quyền ưu tiên trong mô phỏng.",
    "RESTORE_MIXED": "Đề xuất trả lại quyền hỗn hợp trong mô phỏng.",
    "EMPTY_RED_READBACK_REQUIRED": "Làn và đoạn nối trống, đèn vào đỏ. Cần đọc lại quyền.",
    "PERMISSION_WRITE_FAILED": "Dừng mô phỏng vì quyền sau lệnh không được xác minh.",
    "CONNECTION_LOST": "Kết nối SUMO đã đóng. Không thể xác nhận lại quyền làn.",
    "CONTROLLER_EXCEPTION": "Dừng lượt vì bộ điều phối không còn hoạt động tin cậy.",
}


def fault_active(key, second, options, plan):
    if options.get("fault") != key:
        return False
    start, end = plan["faults"].get(key, (0, plan["cutoff_s"] + 1))
    return start <= second < end


class Observer:
    def __init__(self, conn, geometry, sites, trips, plan, options, policy, assignments):
        self.conn, self.g, self.sites, self.trips = conn, geometry, sites, trips
        self.plan, self.options, self.policy = plan, options, policy
        self.assignments = assignments
        self.flow = PersonFlow(policy.settings["flow_window_s"])
        self.predictor = Predictor(
            tuple(
                sorted(
                    r["original_departure_s"]
                    for r in trips.values()
                    if r["corridor_group"].startswith("east")
                )
            )
        )
        self.live_loops = set(conn.inductionloop.getIDList())
        self.lane = conn.lane
        self.capacity = policy.settings["capacity_veh_h"]
        if (
            self.permissions() != geometry.baseline_permissions
            or abs(geometry.length_m - conn.lane.getLength(geometry.lane)) > 0.01
        ):
            raise ValueError("fixture_live_topology_mismatch")

    def permissions(self):
        return tuple(sorted(self.lane.getAllowed(self.g.lane)))

    def level(self, identifier, second):
        assignment = self.assignments.get(identifier)
        if assignment and assignment["computed_s"] <= second < assignment["expires_s"]:
            return assignment["tier"]
        return None

    def capture(self, second, restricted):
        lane = self.lane
        permissions = self.permissions()
        occupants = tuple(sorted(lane.getLastStepVehicleIDs(self.g.lane)))
        connectors = tuple(
            sorted(
                {
                    identifier
                    for v in self.g.via_lanes
                    for identifier in lane.getLastStepVehicleIDs(v)
                }
            )
        )
        classes = {i: self.conn.vehicle.getVehicleClass(i) for i in occupants}
        incompatible = tuple(
            i
            for i, c in classes.items()
            if restricted and (c not in permissions or self.level(i, second) not in PRIORITY)
        )
        lamps = {k: self.conn.trafficlight.getRedYellowGreenState(k) for k in self.sites}
        signal_valid = all(
            state in {p["state"] for p in self.sites[k]["phases"]} for k, state in lamps.items()
        )
        red = all(lamps[self.g.entry_signal][index] == "r" for index in self.g.entry_indices)
        detectors_current = set(self.g.flow_detectors) <= self.live_loops
        ids = {
            i
            for detector in self.g.flow_detectors
            if detector in self.live_loops
            for i in self.conn.inductionloop.getLastStepVehicleIDs(detector)
        }
        self.flow.push(second, ids, self.trips, {i: self.level(i, second) for i in ids})
        injected = self.options.get("fault")
        active = fault_active(injected, second, self.options, self.plan) if injected else False
        forecast_t, vehicle_h = self.predictor.estimate(
            second, self.policy.settings, not (injected == "missing_forecast")
        )
        capacity = None if active and injected == "missing_capacity" else self.capacity
        flows = self.flow.measure(second, capacity)
        snapshot = Observation(
            second,
            second,
            forecast_t,
            vehicle_h,
            capacity,
            flows,
            True,
            detectors_current,
            signal_valid,
            red,
            None,
            occupants,
            connectors,
            permissions,
            incompatible,
        )
        raw = asdict(snapshot) | {"lanes_actual_vclass": classes, "signal_actual": lamps}
        if active:
            if injected in HAZARDS:
                snapshot = replace(snapshot, hazard=HAZARDS[injected])
            if injected == "stale":
                snapshot = replace(snapshot, data_second=second - 10)
            if injected == "signal_mismatch":
                snapshot = replace(snapshot, signal_valid=False)
            if injected == "missing_detector":
                snapshot = replace(snapshot, detectors_valid=False)
            if injected == "blocking_lane":
                snapshot = replace(snapshot, occupants=(*snapshot.occupants, "injected-occupied"))
            if injected == "unexpected_vehicle" and restricted:
                snapshot = replace(
                    snapshot, incompatible=(*snapshot.incompatible, "injected-class")
                )
        return snapshot, raw


def sparse_vehicles(link, ids, trips):
    frames = []
    for slot, i in enumerate(sorted(ids)[:12]):
        x, y = link.vehicle.getPosition(i)
        frames.append({"frame_slot": slot, "x_m": x, "y_m": y, "category": trips[i]["mode"]})
    return frames


def make_signals(link, out, network, geometry, audit, plan, setup, manifest):
    controllers = []
    policy_name = "pressure" if "pressure" in setup else "fixed"
    for site in audit["sites"]:
        c = SignalController(
            site,
            {
                "network_sha256": geometry.network_hash,
                "settings": plan["signal"],
                "registry_id": "dpla-lab-pressure-v1",
                "file_sha256": manifest["plan_sha256"],
            },
            policy_name,
        )
        directory = out / f"tls-{site['id']}"
        directory.mkdir()
        record = manifest.copy() | {"signal_bundle": str(network), "signal_output": str(directory)}
        controllers.append((c, record))
        c.start(link, directory, record)
    return controllers


def decide(link, observation, raw, machine, geometry, run, options):
    previous = machine.state
    met, prediction, trigger_reason, proposal, verdict = machine.inspect(observation)
    write_reason = None
    after = observation.permissions
    if proposal and verdict.accepted:
        if proposal.write_permissions:
            try:
                link.lane.setAllowed(geometry.lane, verdict.expected_permissions)
                after = tuple(sorted(link.lane.getAllowed(geometry.lane)))
                machine.commit(proposal, verdict, observation.second, after)
            except Exception:
                # The write may have reached SUMO. Stop without guessing either permission set.
                write_reason = "PERMISSION_WRITE_FAILED"
                try:
                    after = tuple(sorted(link.lane.getAllowed(geometry.lane)))
                except Exception:
                    after = None
                machine.state = ABORT
        else:
            machine.commit(proposal, verdict, observation.second, after)
    reason = write_reason or (
        verdict.reason
        if verdict and not verdict.accepted
        else (proposal.reason if proposal else trigger_reason)
    )
    return {
        "schema_version": 1,
        "decision_id": f"{run}-{observation.second}",
        "run_id": run,
        "time_s": observation.second,
        "data_class": "SIMULATED",
        "lane_id": geometry.lane,
        "network_version": "dpla-lab-v1",
        "network_sha256": geometry.network_hash,
        "policy_version": machine.policy.policy_id,
        "cms_policy": options["cms_variant"],
        "cms_weights": options["cms_weights"],
        "previous_state": previous,
        "proposed_state": proposal.next_state if proposal else previous,
        "actual_state": machine.state,
        "trigger_met": met,
        "trigger_reason": trigger_reason,
        "safety_gate": asdict(verdict) if verdict else None,
        "reason": reason,
        "reason_vi": MESSAGES.get(reason, "Giữ chế độ mô phỏng theo điều kiện đã ghi."),
        "abort_reason": reason if machine.state == ABORT else None,
        "warning_remaining_s": machine.countdown(observation.second),
        "predicted_v_c": prediction,
        "forecast_source": "DECLARED_SYNTHETIC_FORWARD_DEMAND",
        "actual_permissions_after": after,
        "actual": raw,
        "evaluation": asdict(observation),
        "fault_injection": options.get("fault"),
    }


def step_metrics(link, edges, tracked_edges):
    counts = [
        (link.edge.getLastStepVehicleNumber(e), link.edge.getLastStepMeanSpeed(e)) for e in edges
    ]
    aggregate = {
        "vehicle_seconds": sum(n for n, _ in counts),
        "vehicle_metres_proxy": sum(n * max(0, v) for n, v in counts),
        "queue": {e: link.edge.getLastStepHaltingNumber(e) for e in tracked_edges},
        "occupancy_percent": {e: link.edge.getLastStepOccupancy(e) for e in tracked_edges},
    }
    return aggregate


def simulate(
    out,
    network,
    geometry,
    audit,
    plan,
    policy,
    options,
    setup,
    trips,
    cms,
    manifest,
    *,
    checkpoint=None,
):
    begin = time.perf_counter()
    port = getFreeSocketPort()
    demand, detectors = out / "demand.rou.xml", out / "detectors.add.xml"
    shutil.copy2(network / detectors.name, detectors)
    command = [
        sumo_binary("sumo"),
        "--net-file",
        str(network / "network.net.xml"),
        "--route-files",
        str(demand),
        "--additional-files",
        str(detectors),
        "--remote-port",
        str(port),
        "--seed",
        str(manifest["seed"]),
        "--no-step-log",
        "true",
        "--time-to-teleport",
        "-1",
        "--collision.action",
        "warn",
        "--tripinfo-output",
        str(out / "tripinfo.xml"),
        "--tripinfo-output.write-unfinished",
        "true",
        "--end",
        str(plan["cutoff_s"] + 1),
    ]
    state, events, frames = [], {}, []
    departures, arrivals = {}, {}
    process, connection = None, None
    controllers = []
    mm = LaneMachine(LaneSafetyGate(geometry.baseline_permissions, policy), policy, "dpla" in setup)
    timings = []
    checkpoints = Counter()
    owner = psutil.Process()
    max_rss = owner.memory_info().rss
    second = 0
    observed_until = 0
    problem = None
    live_observer = getattr(checkpoint, "observe", None)
    with (
        (out / "sumo.log").open("x", encoding="utf-8") as log,
        (out / "lane-timeline.jsonl").open("x", encoding="utf-8") as decisions,
        (out / "transport-events.jsonl").open("x", encoding="utf-8") as event_log,
    ):
        try:
            process = subprocess.Popen(command, cwd=out, stdout=log, stderr=subprocess.STDOUT)
            child = psutil.Process(process.pid)
            connection = traci.connect(
                port=port, numRetries=15, waitBetweenRetries=0.12, host="127.0.0.1", proc=process
            )
            controllers = make_signals(
                connection, out, network, geometry, audit, plan, setup, manifest
            )
            sites = {row["id"]: row for row in audit["sites"]}
            levels = cms if "cms" in setup else {}
            observer = Observer(connection, geometry, sites, trips, plan, options, policy, levels)
            public_edges = [e for e in connection.edge.getIDList() if not e.startswith(":")]
            tracked = ("main_e", "main_w", "approach_e", "cross1_n", "cross2_s", "alt2_e")
            for second in range(1, plan["cutoff_s"] + 1):
                start = time.perf_counter()
                if fault_active("disconnect", second, options, plan):
                    connection.close(wait=False)
                    connection = None
                    raise RuntimeError("CONNECTION_LOST")
                if fault_active("controller_exception", second, options, plan):
                    raise RuntimeError("CONTROLLER_EXCEPTION")
                connection.simulationStep()
                if connection.simulation.getTime() != second:
                    raise RuntimeError("SIMULATION_CLOCK_MISMATCH")
                observed_until = second
                if checkpoint is None:
                    for controller, _ in controllers:
                        controller.step(second)
                departed = connection.simulation.getDepartedIDList()
                arrived = connection.simulation.getArrivedIDList()
                teleport = connection.simulation.getStartingTeleportIDList()
                collisions = connection.simulation.getCollidingVehiclesIDList()
                encountered = set(departed) | set(arrived)
                if (
                    set(departed) & departures.keys()
                    or set(arrived) & arrivals.keys()
                    or not encountered <= trips.keys()
                ):
                    raise RuntimeError("DEMAND_EVENT_ID_MISMATCH")
                departures.update((i, second) for i in departed)
                arrivals.update((i, second) for i in arrived)
                checkpoints["teleports"] += len(teleport)
                checkpoints["collision_involvements"] += len(collisions)
                if departed or arrived or teleport or collisions:
                    append(
                        event_log,
                        {
                            "time_s": second,
                            "departed": sorted(departed),
                            "arrived": sorted(arrived),
                            "teleports": sorted(teleport),
                            "collision_involvements": sorted(collisions),
                        },
                    )
                if teleport or collisions:
                    raise RuntimeError("SUMO_ADVERSE_SAFETY_EVENT")
                if checkpoint is not None:
                    for controller, _ in controllers:
                        controller.step(second)
                obs, raw = observer.capture(second, mm.permissions == mm.gate.restricted)
                row = decide(connection, obs, raw, mm, geometry, manifest["run_id"], options)
                append(decisions, row)
                state.append(row)
                events[second] = step_metrics(connection, public_edges, tracked)
                if second % 30 == 0:
                    frames.append(
                        {
                            "time_s": second,
                            "state": mm.state,
                            "lane": geometry.lane,
                            "warning_remaining_s": row["warning_remaining_s"],
                            "signal": raw["signal_actual"],
                            "incident": obs.hazard,
                            "vehicles": sparse_vehicles(connection, raw["occupants"], trips),
                            "replay_source": "lane-timeline.jsonl",
                        }
                    )
                    max_rss = max(max_rss, owner.memory_info().rss + child.memory_info().rss)
                timings.append((time.perf_counter() - start) * 1000)
                if mm.state == ABORT:
                    raise RuntimeError(row["abort_reason"])
                if checkpoint is not None:
                    checkpoint(second)
                if live_observer is not None:
                    live_observer(
                        second,
                        connection,
                        {"completed": len(arrivals), "lane": row, "scheduled": len(trips)},
                    )
            if mm.permissions != mm.gate.baseline:
                raise RuntimeError("CUTOFF_WITH_RESTRICTED_LANE")
            if not set(arrivals) <= departures.keys():
                raise RuntimeError("UNMATCHED_ARRIVAL")
        except Exception as exc:
            problem = f"{type(exc).__name__}:{exc}"
            append(
                decisions,
                {
                    "schema_version": 1,
                    "time_s": second,
                    "run_id": manifest["run_id"],
                    "actual_state": ABORT,
                    "observed_lane_state_s": (state[-1]["time_s"] if state else None),
                    "last_known_permissions": mm.permissions,
                    "current_permissions_verified": False,
                    "abort_reason": problem,
                },
            )
        finally:
            if connection is not None:
                try:
                    connection.close(wait=False)
                except Exception as exc:
                    problem = problem or f"Close:{type(exc).__name__}"
            if process is not None:
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.terminate()
                    process.wait(timeout=5)
                    problem = problem or "PROCESS_CLOSE_TIMEOUT"
            for c, record in controllers:
                c.close(record)
    return {
        "status": "FAILED" if problem else "COMPLETED",
        "error": problem,
        "steps": len(state),
        "last_attempt_s": second,
        "observed_until_s": observed_until,
        "wall_s": time.perf_counter() - begin,
        "peak_sampled_combined_rss_bytes": max_rss,
        "step_latency_ms": timings,
        "controller": {c.id: m["signal"] for c, m in controllers},
        "events": dict(checkpoints),
        "departures": departures,
        "arrivals": arrivals,
        "states": state,
        "metrics": events,
        "frames": frames,
    }

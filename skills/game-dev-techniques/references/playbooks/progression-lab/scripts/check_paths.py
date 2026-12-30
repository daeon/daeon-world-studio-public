"""Check a finite set of one-time progression choices. No game code is executed."""

import argparse
import heapq
import json
import math
import sys

MAX_STATES = 50_000


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique_object(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "duplicate JSON key")
    return obj


def name(value):
    return isinstance(value, str) and value.isprintable() and bool(value.strip())


def parse(model):
    require(isinstance(model, dict) and model.keys() <= {"start", "actions", "goals"},
            "expected an object with actions, goals and optional start")
    rows = model.get("actions")
    require(isinstance(rows, list) and 1 <= len(rows) <= 64, "supply 1–64 actions")
    bits = {}
    for i, row in enumerate(rows):
        fields = {"id", "cost", "give", "requires", "any_of", "seconds"}
        require(isinstance(row, dict) and row.keys() <= fields, f"bad fields in action {i + 1}")
        key = row.get("id")
        require(name(key) and key not in bits, f"invalid or duplicate id in action {i + 1}")
        bits[key] = 1 << i

    def mask(ids, label, mandatory=False):
        require(isinstance(ids, list) and (ids or not mandatory), f"invalid list for {label}")
        result = 0
        for key in ids:
            require(name(key) and key in bits and not result & bits[key],
                    f"unknown or repeated id in {label}: {key!r}")
            result |= bits[key]
        return result

    resources = set()

    def amounts(table, label):
        require(isinstance(table, dict), f"{label} needs a resource object")
        for key, value in table.items():
            require(name(key) and type(value) is int and value >= 0,
                    f"{label} needs named nonnegative integer amounts")
            resources.add(key)
        require(len(resources) <= 64, "limit the model to 64 resources")
        return table

    start = amounts(model.get("start", {}), "start")
    targets = mask(model.get("goals"), "goals", True)
    actions = []
    for row in rows:
        key = row["id"]
        seconds = row.get("seconds", 0)
        require(type(seconds) in (int, float) and 0 <= seconds <= sys.float_info.max / 128
                and math.isfinite(seconds), f"{key} needs a finite nonnegative duration")
        actions.append((key, bits[key], seconds,
                        mask(row.get("requires", []), key + ".requires"),
                        mask(row.get("any_of", []), key + ".any_of", "any_of" in row),
                        amounts(row.get("cost", {}), key + ".cost"),
                        amounts(row.get("give", {}), key + ".give")))
    return start, targets, actions


def check(model):
    start, targets, actions = parse(model)
    # With fixed, one-time costs and gains, a set of completed actions determines
    # both balance and total duration. The first path to each set suffices.
    queue = [(0, 0, start)]
    parent = {0: None}
    reached = {}
    stranded = None

    def trace(state):
        route = []
        while state:
            state, key = parent[state]
            route.append(key)
        return " -> ".join(reversed(route)) or "(start)"

    while queue:
        elapsed, state, wallet = heapq.heappop(queue)
        if state & targets:
            reached.setdefault(state & targets, (elapsed, state))
            continue
        can_move = False
        for key, bit, seconds, needed, one, cost, give in actions:
            if state & bit or state & needed != needed or (one and not state & one):
                continue
            if any(wallet.get(k, 0) < v for k, v in cost.items()):
                continue
            can_move = True
            nxt = state | bit
            if nxt in parent:
                continue
            require(len(parent) < MAX_STATES, f"incomplete at {MAX_STATES} states, narrow the model")
            balance = wallet.copy()
            for k, v in cost.items():
                balance[k] = balance.get(k, 0) - v
            for k, v in give.items():
                balance[k] = balance.get(k, 0) + v
            parent[nxt] = state, key
            heapq.heappush(queue, (elapsed + seconds, nxt, balance))
        # Every path is finite, so every trapped branch ends at a non-goal sink.
        if not can_move and stranded is None:
            stranded = state

    print(f"Explored {len(parent)} states")
    for key, bit, *_ in actions:
        if not bit & targets:
            continue
        if bit in reached:
            seconds, state = reached[bit]
            print(f"{key}: minimum {seconds} s via {trace(state)}")
        else:
            print(f"{key}: unreachable")
    print("No stranded paths" if stranded is None else f"Stranded path: {trace(stranded)}")
    return int(stranded is not None or len(reached) != targets.bit_count())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", help="path to JSON or - for standard input")
    args = parser.parse_args()
    try:
        if args.model == "-":
            return check(json.load(sys.stdin, object_pairs_hook=unique_object))
        with open(args.model, encoding="utf-8") as file:
            return check(json.load(file, object_pairs_hook=unique_object))
    except (ValueError, OSError, OverflowError, RecursionError) as error:
        print(f"Cannot analyze: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())

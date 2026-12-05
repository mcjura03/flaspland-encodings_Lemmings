"""
Give the trains of a Flatland environment a length.

A train of length L is represented by L+1 agents: the head (the original train)
and L cars that start at the same cell, facing the same way, with the same
target. A train of length 0 js only the head. The cars are appended after all heads, ordered by head id and then by
car number, which is the id convention of encodings/extensions/length.lp.

Writes, next to OUT:
    OUT.pkl         environment for `flaspland solve` (heads + cars)
    OUT.lp          the same environment as clingo facts
    OUT-length.lp   the length/2 facts for encodings/extensions/length.lp
    OUT.png         picture of the environment (skip with --no-png)

Examples
--------
    python tools/lengthen.py envs/test/test.pkl envs/test/test-len --length 0=3 1=2
    python tools/lengthen.py envs/pkl/env_001.pkl envs/len/env_001 --all 3
"""

import argparse
import copy
import pickle
import sys
from pathlib import Path

from flaspland.modules.convert import convert_to_clingo


def parse_lengths(items):
    lengths = {}
    for item in items:
        try:
            train, length = item.split("=")
            lengths[int(train)] = int(length)
        except ValueError:
            raise SystemExit(f"--length expects TRAIN=LENGTH, e.g. 0=3, got {item!r}")
    return lengths


def lengthen(env, lengths, extra_steps=0):
    """ append the cars to env (in place) and return the number of added agents """
    heads = len(env.agents)
    for train, length in lengths.items():
        if not 0 <= train < heads:
            raise SystemExit(f"train {train} does not exist (the environment has trains 0..{heads - 1})")
        if length < 0:
            raise SystemExit(f"train {train}: length must be >= 0, got {length}")
        if env.agents[train].speed_counter.max_speed != 1:
            raise SystemExit(f"train {train}: only trains with speed 1 can have a length")

    cars = []
    for train in sorted(lengths):
        head = env.agents[train]
        for k in range(1, lengths[train] + 1):
            car = copy.deepcopy(head)
            car.handle = heads + len(cars)
            # the car arrives k steps after its head
            car.latest_arrival = head.latest_arrival + k
            if car.waypoints_latest_arrival:
                car.waypoints_latest_arrival = list(car.waypoints_latest_arrival)
                car.waypoints_latest_arrival[-1] = car.latest_arrival
            cars.append(car)

    env.agents.extend(cars)
    env.number_of_agents = len(env.agents)
    # the last car arrives max(L) steps after its head
    env._max_episode_steps += max(lengths.values(), default=0) + extra_steps
    # rebuild the per-agent state (dones, distance map, ...) without touching rail or schedule
    env.reset(regenerate_rail=False, regenerate_schedule=False)
    assert len(env.agents) == heads + len(cars)
    return len(cars)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("env", help="input environment (.pkl)")
    parser.add_argument("out", help="output path without extension, e.g. envs/test/test-len")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--length", nargs="+", metavar="TRAIN=LENGTH", help="lengths of single trains, e.g. 0=3 1=2")
    group.add_argument("--all", type=int, metavar="LENGTH", help="give every train this length")
    parser.add_argument("--extra-steps", type=int, default=0, metavar="N",
                        help="make the episode N steps longer (besides the max(L) steps that are always added)")
    parser.add_argument("--no-png", action="store_true", help="do not render a picture")
    args = parser.parse_args(argv)

    with open(args.env, "rb") as f:
        env = pickle.load(f)

    lengths = {z: args.all for z in range(len(env.agents))} if args.all is not None else parse_lengths(args.length)
    heads = len(env.agents)
    added = lengthen(env, lengths, args.extra_steps)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out.with_suffix(".pkl"), "wb") as f:
        pickle.dump(env, f)
    out.with_suffix(".lp").write_text(convert_to_clingo(env))
    facts = "".join(f"length({z},{l}).\n" for z, l in sorted(lengths.items()))
    Path(f"{out}-length.lp").write_text(f"% {heads} heads, {added} cars (ids {heads}..{heads + added - 1})\n" + facts)
    if not args.no_png:
        from flatland.utils.rendertools import RenderTool
        renderer = RenderTool(env, gl="PILSVG")
        renderer.reset()
        renderer.render_env(show=True, show_observations=False, show_predictions=False)
        renderer.gl.save_image(str(out.with_suffix(".png")))

    print(f"{heads} heads + {added} cars -> {out}.pkl, {out}.lp, {out}-length.lp")
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""
python tools/lenghten.py example/example-env.pkl example/example-len --length 0=2 1=1
"""
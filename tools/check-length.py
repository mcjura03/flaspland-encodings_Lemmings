"""
Solve an environment with clingo, run the plan in Flatland and check that every
train with a length behaves like one rigid train.

Checks:
  1. clingo finds a plan and reports no length_error/2 atoms,
  2. every agent (heads and cars) has arrived when the plan is over,
  3. car K of a train is, at every step, exactly K cells behind its head on the
     head's trajectory (off the map before it, gone after the target),
     measured in the Flatland simulation, not in the ASP model.

Exit code 0 if all checks pass, 1 otherwise.

Example
-------
    python tools/check-length.py envs/test/test-len.pkl setting-length.lp \
        envs/test/test-len-length.lp -- -c h=45
"""

import argparse
import pickle
import sys

import clingo
from flatland.envs.step_utils.states import TrainState

from flaspland.modules.actionlist import build_action_list
from flaspland.modules.convert import convert_to_clingo


def solve(env, encodings, clingo_args):
    """ return (actions, coupled, errors) of the last model, or None if there is none """
    ctl = clingo.Control(clingo_args)
    for f in encodings:
        ctl.load(f)
    ctl.add("base", [], convert_to_clingo(env))
    ctl.add("base", [], "#show action/3. #show coupled/3. #show length_error/2.")
    ctl.ground([("base", [])])
    last = None
    with ctl.solve(yield_=True) as handle:
        for model in handle:
            last = model.symbols(shown=True)
    if last is None:
        return None
    coupled = [tuple(a.number for a in s.arguments) for s in last if s.name == "coupled"]
    errors = [str(s) for s in last if s.name == "length_error"]
    actions = build_action_list([[s for s in last if s.name == "action"]]) if any(s.name == "action" for s in last) else []
    return actions, coupled, errors


def position(agent):
    """ cell of an agent, None while it is off the map """
    return agent.current_configuration[0] if agent.current_configuration is not None else None


def simulate(env, actions):
    """ run the plan; trace[t][a] = (position or None, done) after step t; trace[-1] is the initial state """
    n = env.get_num_agents()
    trace = [[(None, False)] * n]
    for t, step in enumerate(actions):
        _, _, dones, _ = env.step(step)
        trace.append([(position(a), a.state == TrainState.DONE) for a in env.agents])
        if dones["__all__"] and t < len(actions) - 1:
            # Flatland stops after global(T) steps, or when everybody has arrived
            if not all(done for _, done in trace[-1]):
                print(f"WARNING: Flatland ended the episode after {t + 1} steps, the plan has {len(actions)}; "
                      f"use a horizon h < global(T) or more steps (tools/lengthen.py --extra-steps)")
            break
    return trace


def head_index(trace, z):
    """ index of head z on its own trajectory after every step (-1 = not on the map yet,
        len(cells) = arrived at the target, then +1 per step) and the trajectory itself """
    cells, idx, out, arrived = [], -1, [], None
    for t, row in enumerate(trace):
        pos, done = row[z]
        if done:
            arrived = t if arrived is None else arrived
            out.append(len(cells) + t - arrived)
        elif pos is not None and (not cells or cells[-1] != pos or idx < 0):
            cells.append(pos)
            idx = len(cells) - 1
            out.append(idx)
        else:
            out.append(idx)
    return out, cells


def check_coupling(trace, coupled):
    problems = []
    for z, k, w in coupled:
        idx, cells = head_index(trace, z)
        target = len(cells)  # index of the target cell (agents vanish when they get there)
        for t, row in enumerate(trace):
            pos, done = row[w]
            want = idx[t] - k
            if want < 0:
                ok, expected = (pos is None and not done), "off the map"
            elif want < target:
                ok, expected = (pos == cells[want] and not done), f"at {cells[want]}"
            else:
                ok, expected = done, "arrived"
            if not ok:
                got = "arrived" if done else ("off the map" if pos is None else f"at {pos}")
                problems.append(f"step {t}: car {k} (agent {w}) of train {z} should be {expected}, but is {got}")
    return problems


def main(argv=None):
    argv = sys.argv[1:] if argv is None else list(argv)
    clingo_args = []
    if "--" in argv:
        i = argv.index("--")
        argv, clingo_args = argv[:i], argv[i + 1:]
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("env", help="environment with cars (.pkl), e.g. made with tools/lengthen.py")
    parser.add_argument("encodings", nargs="+", help="encodings and fact files, e.g. setting-length.lp OUT-length.lp")
    parser.add_argument("-v", "--verbose", action="store_true", help="print the position of every agent at every step")
    args = parser.parse_args(argv)

    with open(args.env, "rb") as f:
        env = pickle.load(f)

    result = solve(env, args.encodings, clingo_args)
    if result is None:
        print("FAIL: no plan (UNSATISFIABLE). Run clingo with -c length_strict=0 to see length_error/2.")
        return 1
    actions, coupled, errors = result
    if errors:
        print("FAIL: length errors: " + " ".join(errors))
        return 1

    trace = simulate(env, actions)
    if args.verbose:
        for t, row in enumerate(trace):
            print(f"{t - 1:>3}: " + "  ".join(f"{a}:{'done' if d else (p if p else '-')}" for a, (p, d) in enumerate(row)))

    problems = check_coupling(trace, coupled)
    not_done = [a for a, (_, done) in enumerate(trace[-1]) if not done]
    if not_done:
        problems.append(f"agents {not_done} have not arrived after {len(actions)} steps")

    trains = sorted({z for z, _, _ in coupled})
    print(f"plan with {len(actions)} steps, {env.get_num_agents()} agents, "
          f"{len(coupled)} cars on trains {trains}")
    if problems:
        print(f"FAIL: {len(problems)} problem(s)")
        for p in problems[:20]:
            print("  " + p)
        return 1
    print("OK: all agents arrived and every car stayed coupled to its head")
    return 0


if __name__ == "__main__":
    sys.exit(main())

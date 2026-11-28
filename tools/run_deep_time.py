"""Forward-time lineage turnover on a ring of occupied habitat patches."""
import argparse
import csv
import json
import math
import random
import statistics
from pathlib import Path
from contextlib import nullcontext


def founder_traits(path, seed, tick, mutation):
    if path is None:
        return [0.5] * 24
    with path.open() as stream:
        for line in stream:
            frame = json.loads(line)
            if (frame["seed"], frame["Tick"], frame["mutate"]) == (seed, tick, mutation):
                agents = frame.get("agents")
                if not agents:
                    raise ValueError("The selected frame needs a living population and detailed agents.")
                traits = [agent["Motility"] for agent in agents]
                if len(traits) < 2 or not all(0 <= value <= 1 for value in traits):
                    raise ValueError("Need two or more founders with motility in [0, 1].")
                return traits
    raise ValueError("Requested ecology frame was absent.")


def simulate(seed, years, generations_per_year, traits, mutation_rate, turnover_rate,
             selection, record=None):
    # Rates describe population-level transitions per patch per generation.
    # A separate RNG for accept/reject preserves paired proposal times and locations.
    proposal = random.Random(seed)
    acceptance = random.Random(str(seed) + "/accept")
    values = traits.copy()
    lineage = list(range(len(values)))
    founders = lineage.copy()
    next_id = len(values)
    total_rate = len(values) * generations_per_year * (mutation_rate + turnover_rate)
    if not math.isfinite(total_rate):
        raise ValueError("Combined annual event rate must be finite.")
    now = 0.0
    mutations = replacements = attempts = 0
    while total_rate:
        next_year = now + proposal.expovariate(total_rate)
        if next_year > years:
            break
        if next_year <= now:
            raise ArithmeticError("Waiting time is smaller than clock precision.")
        now = next_year
        site = proposal.randrange(len(values))
        parent = lineage[site]
        previous = parent
        if proposal.random() < mutation_rate / (mutation_rate + turnover_rate):
            # Reflect at trait boundaries so proposals do not pile up at 0 and 1.
            raw = (values[site] + proposal.uniform(-0.08, 0.08)) % 2
            values[site] = min(raw, 2 - raw)
            lineage[site] = next_id
            next_id += 1
            mutations += 1
            event = "trait substitution"
        else:
            attempts += 1
            target = (site + proposal.choice((-1, 1))) % len(values)
            optimum = (0.25, 0.75)[target % 2]
            advantage = abs(values[target] - optimum) - abs(values[site] - optimum)
            probability = 1 / (1 + math.exp(-selection * advantage))
            if acceptance.random() >= probability:
                continue
            previous = lineage[target]
            founders[target] = founders[site]
            values[target] = values[site]
            lineage[target] = parent
            site = target
            replacements += 1
            event = "patch replacement"
        if record is not None:
            record((now, event, site, parent, previous, lineage[site], founders[site], values[site]))
    return dict(years=years, generations=years * generations_per_year, seed=seed,
                substitutions=mutations, replacement_attempts=attempts, replacements=replacements,
                surviving_founders=len(set(founders)), surviving_variants=len(set(lineage)),
                mean_mismatch=statistics.mean(abs(v - (0.25, 0.75)[i % 2]) for i, v in enumerate(values)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--years", type=float, default=3.5e9)
    parser.add_argument("--generations-per-year", type=float, default=1)
    parser.add_argument("--mutation-rate", type=float, default=1e-8,
                        help="effective trait substitutions per patch per generation")
    parser.add_argument("--turnover-rate", type=float, default=5e-8,
                        help="neighbor replacement proposals per patch per generation")
    parser.add_argument("--seed", type=int, default=73000)
    parser.add_argument("--worlds", type=int, default=24)
    parser.add_argument("--frames", type=Path)
    parser.add_argument("--frame-seed", type=int, default=42000)
    parser.add_argument("--frame-tick", type=int, default=500)
    parser.add_argument("--frame-control", action="store_true")
    args = parser.parse_args()
    if not all(math.isfinite(v) and v >= 0 for v in
               (args.years, args.generations_per_year, args.mutation_rate, args.turnover_rate)):
        parser.error("Time and rates must be finite and nonnegative.")
    if args.generations_per_year == 0 or args.worlds < 1:
        parser.error("Generation frequency and replicate count must be positive.")
    traits = founder_traits(args.frames, args.frame_seed, args.frame_tick, not args.frame_control)
    args.output.mkdir(parents=True, exist_ok=False)
    manifest = dict(vars(args), schema="cells-deep-time-v1", founder_traits=traits,
                    selection_strengths=[0, 6], habitat_optima=[0.25, 0.75], mutation_step=0.08)
    del manifest["output"]
    (args.output / "manifest.json").write_text(json.dumps(manifest, default=str, indent=2))
    with (args.output / "worlds.csv").open("w", newline="") as stream:
        summary = None
        for index in range(args.worlds):
            for selection in (0, 6):
                with (args.output / f"events-{selection}.csv").open("w", newline="") if index == 0 else nullcontext() as trace:
                    record = None
                    if trace:
                        record = csv.writer(trace).writerow
                        record(("year", "event", "site", "source_variant", "previous_variant",
                                "new_variant", "founder", "motility"))
                    result = simulate(args.seed + index, args.years, args.generations_per_year,
                                      traits, args.mutation_rate, args.turnover_rate, selection, record)
                result["selection"] = selection
                if summary is None:
                    summary = csv.DictWriter(stream, result)
                    summary.writeheader()
                summary.writerow(result)


if __name__ == "__main__":
    main()

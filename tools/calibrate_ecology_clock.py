"""Measure finite-horizon persistence of new motility variants in ecology exports."""
import argparse
import csv
import json
import math
import random
import statistics
from collections import defaultdict
from pathlib import Path

WINDOW = 50
FOLLOWUP = 50


def read_pilot(root):
    manifest = json.loads((root / "manifest.json").read_text())
    ticks = manifest["ticks"]
    if ticks <= FOLLOWUP or (ticks - FOLLOWUP) % WINDOW:
        raise ValueError("Use complete 50-tick windows followed by 50 ticks of follow-up.")
    groups = defaultdict(list)
    with (root / "lifecycle.jsonl").open() as stream:
        for line in stream:
            event = json.loads(line)
            groups[event["seed"], event["mutate"]].append(event)
    expected = {(s, arm) for s in range(manifest["firstSeed"], manifest["firstSeed"] + manifest["worlds"])
                for arm in (False, True)}
    if set(groups) != expected:
        raise ValueError("Pilot is missing worlds or controls.")
    counts = {}
    for (seed, arm), events in groups.items():
        records = {}
        last_alive = {}
        for event in events:
            agent = event["agent"]
            ident = agent["Id"]
            if event["kind"] == "death":
                last_alive[ident] = event["Tick"] - 1
            else:
                records[ident] = (agent["ParentId"], agent["Motility"], event["Tick"])
                last_alive[ident] = ticks
        bins = [0] * ((ticks - FOLLOWUP) // WINDOW)
        births = candidates = 0
        same_trait_alive = last_alive.copy()
        descendant_origins = 0
        for ident in reversed(sorted(records)):
            parent, trait, birth = records[ident]
            if parent < 0:
                continue
            if not parent < ident:
                raise ValueError("Expected parents to precede offspring.")
            last_alive[parent] = max(last_alive[parent], last_alive[ident])
            if trait == records[parent][1]:
                same_trait_alive[parent] = max(same_trait_alive[parent], same_trait_alive[ident])
            if birth <= ticks - FOLLOWUP:
                births += 1
                if trait != records[parent][1]:
                    candidates += 1
                    if last_alive[ident] >= birth + FOLLOWUP:
                        descendant_origins += 1
                    if same_trait_alive[ident] >= birth + FOLLOWUP:
                        bins[(birth - 1) // WINDOW] += 1
        if not arm and candidates:
            raise ValueError("Mutation-disabled control changed trait.")
        if arm:
            counts[seed] = (bins, births, candidates, descendant_origins)
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("training", "holdout", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    training = read_pilot(args.training)
    holdout = read_pilot(args.holdout)
    if training.keys() & holdout.keys():
        raise ValueError("Training and evaluation seeds overlap.")
    profiles = [row[0] for row in training.values()]
    rates = list(map(statistics.mean, zip(*profiles)))
    flat = statistics.mean(rates)
    if any(len(row[0]) != len(rates) for row in holdout.values()):
        raise ValueError("Evaluation horizon differs.")
    args.output.mkdir()
    with (args.output / "overlap.csv").open("w", newline="") as stream:
        out = csv.writer(stream, lineterminator="\n")
        out.writerow(("seed","window_end_tick","observed","constant_expected","age_specific_expected","sampled_events"))
        for seed, (bins, _, _, _) in sorted(holdout.items()):
            rng = random.Random(seed)
            for i, (observed, expected) in enumerate(zip(bins, rates)):
                t = 0
                sampled = 0
                if expected:
                    while True:
                        t += rng.expovariate(expected / WINDOW)
                        if t > WINDOW:
                            break
                        sampled += 1
                out.writerow((seed,(i+1)*WINDOW,observed,flat,expected,sampled))
    totals = [sum(row[0]) for row in holdout.values()]
    summary = dict(training_worlds=len(training), holdout_worlds=len(holdout), window_ticks=WINDOW,
                   followup_ticks=FOLLOWUP, expected_events_by_window=rates,
                   eligible_births=sum(row[1] for row in holdout.values()),
                   changed_births=sum(row[2] for row in holdout.values()),
                   surviving_descendant_lines=sum(row[3] for row in holdout.values()),
                   persistent_trait_origins=sum(totals), predicted_mean_total=sum(rates),
                   observed_mean_total=statistics.mean(totals), observed_sd=statistics.stdev(totals),
                   poisson_model_sd=math.sqrt(sum(rates)))
    for label, prediction in (("constant",[flat]*len(rates)),("age_specific",rates)):
        summary[label+"_window_mae"] = statistics.mean(abs(y-p) for bins,_,_,_ in holdout.values()
                                                       for y,p in zip(bins,prediction))
    (args.output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")


if __name__ == "__main__":
    main()

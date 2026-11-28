"""Couple individual foraging decisions to lineage competition in digital habitats."""
import argparse
import csv
import math
import random
from pathlib import Path

from run_pathway_evolution import ANCESTOR, PATCHES, RATE, YEARS, mutate, phenotype


class Forager:
    def __init__(self, genome, by_resource):
        self.by_resource = by_resource
        self.genome = genome
        self.values = {}

    def forage(self, menu, explore, random_action, learn):
        keys = menu if self.by_resource else ((menu, 0), (menu, 1))
        estimates = [self.values.get(key, 0.0) for key in keys]
        if explore < 0.15 or estimates[0] == estimates[1]:
            action = random_action
        else:
            action = int(estimates[1] > estimates[0])
        distance = phenotype(self.genome)[menu[action]]
        reward = (1 / distance if distance else 0) - 0.035 * len(self.genome)
        if learn:
            prior = estimates[action]
            self.values[keys[action]] = prior + 0.35 * (reward - prior)
        return reward


def simulate(seed, mode):
    learn = mode != "random"
    by_resource = mode == "resource"
    schedule = random.Random(seed)
    policy = random.Random(str(seed) + '/policy')
    population = [Forager(ANCESTOR, by_resource) for _ in range(PATCHES)]
    gain = decisions = 0
    now = 0
    while True:
        now += schedule.expovariate(PATCHES * RATE)
        if now > YEARS:
            break
        source = schedule.randrange(PATCHES)
        if schedule.random() < 1 / 6:
            noise = (schedule.random(), schedule.random(), schedule.randrange(6), schedule.randrange(7))
            target = source
            child_genome = mutate(population[source].genome, noise, True)
        else:
            target = (source + schedule.choice((-1, 1))) % PATCHES
            child_genome = population[source].genome
        incumbent = population[target]
        challenger = Forager(child_genome, by_resource)
        # Both contenders experience the same local menu. A reversal changes the
        # resource represented by the first patch index halfway through the scenario.
        first = (target + int(now >= YEARS / 2) * 2) % 4
        menu = (first, (first + 1) % 4)
        totals = [0.0, 0.0]
        for _ in range(4):
            explore, action = policy.random(), policy.randrange(2)
            for index, agent in enumerate((incumbent, challenger)):
                totals[index] += agent.forage(menu, explore, action, learn)
        gain += sum(totals)
        decisions += 8
        advantage = (totals[1] - totals[0]) / 4
        if schedule.random() < 1 / (1 + math.exp(-6 * advantage)):
            population[target] = challenger
    # Freeze both arms and score each survivor on both its experienced menu and
    # the same menu with the choices swapped. Pair random draws across arms.
    probe = random.Random(str(seed) + '/probe')
    scores = [0.0, 0.0]
    for site, agent in enumerate(population):
        first = (site + 2) % 4
        menu = (first, (first + 1) % 4)
        for _ in range(64):
            explore, choice = probe.random(), probe.randrange(2)
            for i, context in enumerate((menu, menu[::-1])):
                scores[i] += agent.forage(context, explore, choice, False)
    return dict(seed=seed, policy=mode, years=YEARS, decisions=decisions,
                mean_reward=gain/decisions, frozen_familiar=scores[0]/(64*PATCHES),
                frozen_swapped=scores[1]/(64*PATCHES),
                multifeed=sum(sum(d > 0 for d in phenotype(a.genome)) >= 2 for a in population))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    with args.output.open('x', newline='') as stream:
        writer = None
        for seed in range(73000, 73024):
            for mode in ("random", "ordered", "resource"):
                row = simulate(seed, mode)
                if writer is None:
                    writer = csv.DictWriter(stream, row, lineterminator='\n')
                    writer.writeheader()
                writer.writerow(row)


if __name__ == '__main__':
    main()

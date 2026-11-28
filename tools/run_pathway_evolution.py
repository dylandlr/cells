"""Digital pathway evolution in the 24-patch deep-time scenario."""
import argparse
import csv
import math
import random
from functools import lru_cache
from pathlib import Path

PATCHES = 24
FEEDS = range(4)
PRODUCT = 6
ANCESTOR = ((0, PRODUCT),)
YEARS = 3.5e9
RATE = 6e-8  # Same total annual proposal rate per patch as the v1 pilot.


@lru_cache(maxsize=32768)
def phenotype(genome):
    """Minimum conversions needed to reach the product from each feed; zero means unreachable."""
    distances = {PRODUCT: 0}
    frontier = {PRODUCT}
    while frontier:
        sources = {a for a, b in genome if b in frontier and a not in distances}
        for a in sources:
            distances[a] = 1 + min(distances[b] for source, b in genome if source == a and b in distances)
        frontier = sources
    return tuple(distances.get(feed, 0) for feed in FEEDS)


def score(genome, feed):
    length = phenotype(genome)[feed]
    return (1 / length if length else 0) - 0.035 * len(genome)


def mutate(genome, noise, variable):
    action, locus, source, destination = noise
    index = int(locus * len(genome))
    if action < 0.25:
        return genome + (genome[index],) if variable and len(genome) < 16 else genome
    if action < 0.40:
        return genome[:index] + genome[index + 1:] if variable and len(genome) > 1 else genome
    prior = genome[index]
    changed = (source, prior[1]) if action < 0.70 else (prior[0], destination)
    return genome[:index] + (changed,) + genome[index + 1:]


def run(seed, variable, selection):
    proposals = random.Random(seed)
    acceptance = random.Random(str(seed) + '/accept')
    residents = [ANCESTOR] * PATCHES
    proposals_count = 0
    first_multi = None
    observations = []
    for epoch in range(1, 11):
        boundary = YEARS * epoch / 10
        # Independent exponential increments per epoch use memorylessness.
        now = YEARS * (epoch - 1) / 10
        while True:
            now += proposals.expovariate(PATCHES * RATE)
            if now > boundary:
                break
            site = proposals.randrange(PATCHES)
            if proposals.random() < 1 / 6:
                noise = (proposals.random(), proposals.random(), proposals.randrange(6), proposals.randrange(7))
                candidate = mutate(residents[site], noise, variable)
                target = site
                proposals_count += 1
            else:
                target = (site + proposals.choice((-1, 1))) % PATCHES
                candidate = residents[site]
            feed = target % 4
            advantage = score(candidate, feed) - score(residents[target], feed)
            if acceptance.random() < 1 / (1 + math.exp(-selection * advantage)):
                residents[target] = candidate
                if first_multi is None and any(d >= 2 for d in phenotype(candidate)):
                    first_multi = now
        ph = [phenotype(g) for g in residents]
        observations.append(dict(seed=seed, variable=variable, selection=selection, years=boundary,
            mutation_proposals=proposals_count, mean_genes=sum(map(len,residents))/PATCHES,
            functional_profiles=len(set(ph)), multistep_capable=sum(max(p)>=2 for p in ph),
            multifeed_capable=sum(sum(d>0 for d in p)>=2 for p in ph),
            locally_functional=sum(p[i%4]>0 for i,p in enumerate(ph)),
            first_multistep_year=first_multi))
    return observations


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    with args.output.open('x', newline='') as stream:
        writer = None
        for seed in range(73000, 73024):
            for variable, selection in ((False, 6), (True, 0), (True, 6)):
                rows = run(seed, variable, selection)
                if writer is None:
                    writer = csv.DictWriter(stream, rows[0], lineterminator='\n')
                    writer.writeheader()
                writer.writerows(rows)


if __name__ == '__main__':
    main()

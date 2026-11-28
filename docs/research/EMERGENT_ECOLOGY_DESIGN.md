# Emergent ecology research and product design

## Product goal

Build a microscope sandbox in which locally sensing cells compete for resources, modify their environment, reproduce, and diversify over generations. Every visible population outcome should be traceable to simulator state and reproducible from a saved experimental configuration. The research goal is to distinguish adaptation, ecological feedback, strategic coordination, and sustained novelty with interventions.

## Benchmark map

| Reference | Capability to match or measure | Acceptance experiment |
| --- | --- | --- |
| [Flow-Lenia](https://deepmind.google/research/publications/106327/) | Conserved substrate and local interactions | Closed-world budgets per tick, recovery after a resource shock, parameter sweeps, and matched null controls. Compare robustness and resource use across substrates with each substrate's rules documented. |
| [ASAL](https://asal.sakana.ai/) | Automated discovery and diversity coverage | Against equal-budget random search, report archive coverage, held-out persistence, and novelty using physical descriptors. Report optional visual embeddings independently. |
| [CARL, ALIFE 2026](https://developmentalsystems.org/carl/) | Feedback-driven discovery and intervention | Compare adaptive interventions against open-loop interventions with equal action budgets on held-out environments. |
| [The Bibites](https://thebibites.com/) | Inspectable agent evolution and continuous reproduction | Replay birth, death, inheritance, and trait trajectories. Track extinction, lineage turnover, and new behaviors across seeds. Compare inspectability with identical observer tasks. |

These systems answer different research questions. Parity is evaluated capability by capability, with independent baselines and reproduction packages.

## Architecture and decisions

1. Start from the spatial automata, keep Unity as the microscope and user interface, and preserve Experiment 001 as a separate frozen comparator. C# keeps the future Unity adapter in the same language as the headless simulation. Existing Unity physiology and lineage components are integration references.
2. The first ecology uses a 2D reflective nutrient field and explicit agents. A tick diffuses nutrient, chooses actions from local state, adds uptake demands, apportions scarce nutrient, resolves internal budgets, and applies births and deaths. Newborns act next tick. CI exercises headless behavior before Unity integration.
3. Material pools are free nutrient, biomass and detritus. The first assay also tracks stored energy, nutrient potential, dissipation, and cumulative external recharge from detritus recycling. Parameters use dimensionless model units. Separate calibration work must justify any organism-specific claim.
4. The initial genome encodes one allocation tradeoff between motility and uptake. Use inherited policies and bounded mutation first. Later compare fixed heuristics, evolved recurrent policies and CTDE-trained policies using the same observations, actuators and budgets. No global state enters an individual policy. Add optional communication through a local, paid field.
5. Unity renders recorded positions and measured event values. The microscope must support pause, frame step, variable playback and seeking, overlays, and lineage inspection. Rendering cadence must remain independent of simulation ticks.

## Experimental protocol

- Begin with paired world seeds and a frozen mutation control. Report time-to-extinction, viable population over time, lineage survival, generation depth, and trait distributions. Report pooled budgets and seed-level contrasts. Pilot runs establish engineering validity.
- Before confirmatory work, freeze development, validation and held-out seed lists, the endpoint and effect margin, run horizon, compute budget, and analysis version. Use independent training restarts for learned policies. Count extinct runs. Use paired bootstrap intervals across whole worlds and publish all seed-level results.
- For adaptation, transplant ancestral and evolved cohorts into matched common gardens and altered environments. Use neutral heritable markers to estimate drift and measure trait–fitness association. Mutation alone can increase trait variation.
- For coordination, compare signal enabled, blocked and shuffled delivery with matched costs. Use counterfactual action checks and an empirical policy profile payoff matrix to quantify incentives and profitable unilateral deviations. For composition, test whether candidate groups retain their function after transplant and whether disrupting interaction removes the effect.
- For sustained novelty, measure discovery across multiple predeclared late windows, persistence after replay and environmental transfer, and archive coverage relative to matched random and fixed-policy controls. Treat finite-run coverage as evidence over that run horizon.

## Agile operating plan

Work in one-week, evidence-gated sprints. At planning, take ready tickets in dependency order and select one experiment and one demo goal. Track Ready, In Progress, Review and Done with a work-in-progress limit of two. At review, run a replay, inspect per-seed evidence, and record deviations and regressions. At retrospective, record one change to the next sprint. Release gates are separate for headless, Unity Play Mode, Windows packaging, and scientific claims.

A ticket is ready when it has an owner role, dependencies, and a falsifiable acceptance check. It is done when code is reviewed, the appropriate checks pass, the run is reproducible, evidence and limitations are recorded, and the backlog state is updated. Sprint 1 review must log replay and budget results. The first retrospective should prioritize whichever failed gate limits the next experiment.

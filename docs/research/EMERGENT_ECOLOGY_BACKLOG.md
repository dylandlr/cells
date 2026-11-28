# Emergent ecology sprint backlog

Estimates use relative story points. Dependencies refer to the IDs below.

| ID | Sprint | Priority / points | Owner role | Depends on | Ticket and acceptance |
| --- | --- | --- | --- | --- | --- |
| ECO-01 | 1 | P0 / 3 | Research | — | Audit the active branch and freeze the initial research design. Record comparator studies, scientific claims, controls and demo gates. |
| ECO-02 | 1 | P0 / 5 | Simulation | 01 | Implement a shared-field ecology with per-tick budget checks, local decisions and proportional uptake. Equal demand against depleted stock splits fairly and all pools stay nonnegative. |
| ECO-03 | 1 | P0 / 5 | Simulation | 02 | Add paid reproduction, bounded inheritance and recycling. Every birth has an older parent and mutation-disabled offspring copy the parent's trait. Starved cells die and return biomass. |
| ECO-04 | 1 | P0 / 3 | Research engineering | 02, 03 | Export a paired pilot with reproducible world seeds, parameterized run provenance, lineage and time-series data. Validate both arms, byte-repeat one seed, and record discrepancies. |
| ECO-05 | 2 | P0 / 5 | Unity | 04 | Add recorded replay to the microscope with sequence/tick verification. Pause, step, speed change and seek preserve the selected agent and recorded state. Verify Play Mode and Windows build. |
| ECO-06 | 2 | P0 / 5 | Research | 04 | Version and profile the kernel. Measure CPU, memory and simulated ticks/s at 100, 1,000 and 10,000 agents on specified hardware. Test snapshot/resume against uninterrupted runs. |
| ECO-07 | 2 | P0 / 5 | Science | 03, 04 | Test selection with common-garden transplants, resource shocks and neutral drift controls. Publish predeclared endpoints, holdouts and paired uncertainty. |
| ECO-08 | 3 | P1 / 8 | Agent learning | 06, 07 | Add interchangeable fixed, evolved recurrent and CTDE policies. Match information, actuator constraints and compute budgets. Freeze parameters during held-out evaluation and include independent restarts. |
| ECO-09 | 3 | P1 / 5 | Ecology | 06 | Add two abiotic resource regimes and local metabolic byproducts. Verify budgets and test whether spatial and temporal niche occupancy separates under perturbation. |
| ECO-10 | 4 | P1 / 8 | Multi-agent research | 08, 09 | Add paid local signaling and test coordination. Export enabled, blocked and shuffled comparisons, counterfactual action changes, and deviation payoffs. |
| ECO-11 | 4 | P1 / 8 | Simulation | 06, 09 | Test reversible adhesion and group-level function. Compare matched adhesive and nonadhesive arms, fragmentation and transplant persistence. |
| ECO-12 | 5 | P1 / 8 | Discovery | 07, 09 | Implement quality-diversity and random search with equal budgets and identical descriptors. Export archives and held-out novelty, coverage, persistence, and resource costs. |
| ECO-13 | 5 | P2 / 5 | Discovery | 12 | Compare feedback-guided interventions to open-loop controls with equal budgets and held-out environments. |
| ECO-14 | 6 | P0 / 5 | Release | 05–13 | Ship benchmark package and comparative report. Include configs, seeds, raw outputs, scripts, replay, run costs, Windows verification and a capability-by-capability evidence matrix. |

Sprint 1 goal: run repeated generations in two matched conditions and verify resource balances and lifecycle events.

| Status | Tickets |
| --- | --- |
| Review | ECO-01 through ECO-04. Implemented and checked locally. See the [sprint review](EMERGENT_ECOLOGY_SPRINT_1.md). |
| Ready after review | ECO-05 through ECO-07 |
| Backlog | ECO-08 through ECO-14 |

Sprints 2–6 are sequencing estimates subject to review against the latest evidence.

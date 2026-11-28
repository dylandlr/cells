# Sprint 1 review

Sprint goal: implement and verify a multi-generation ecology with a matched mutation control.

## Reproduce the pilot

From the repository root with .NET 8:

```powershell
dotnet run --project Tests/Headless/Cells.HeadlessChecks.csproj -c Release -- --ecology-pilot artifacts/ecology-42000 42000 24 500
```

The output directory must be empty. The manifest records the schema, scenario version through the schema identifier, seed range, conditions and frame interval. The source revision defines the fixed kernel parameters. The per-world summary covers both arms, the lifecycle stream includes all founders and birth/death events, and the time series samples aggregates every ten ticks. For the first world in each arm, frames also carry the agents and a row-major nutrient grid (index = y × grid size + x). Agent coordinates and resource quantities are dimensionless. Division uses a budding-style identity convention: the parent retains its ID and genome, the child gets a new ID, and their remaining biomass and stored energy split equally.

## Observed results

24 paired worlds, seeds 42000–42023, over 500 ticks each with 24 founders per world. Both arms use identical starting worlds and the same fixed chemotaxis decision rule, with inherited motility modifying movement probability and uptake. Mutation is the only configuration difference.

| Metric | Mutation disabled | Mutation enabled |
| --- | ---: | ---: |
| Mean final population | 60.375 | 68.000 |
| Mean births per world | 313.917 | 326.958 |
| Mean deaths per world | 277.542 | 282.958 |
| Mean surviving founder lineages | 6.667 | 6.917 |
| Deepest lineage observed | 11 generations | 11 generations |
| Extinctions | 0 / 24 | 0 / 24 |

The paired final-population difference averaged +7.625 agents (range −8 to +21). This exploratory result motivates the common-garden and drift tests in ECO-07. The pilot demonstrates inherited variation and population turnover. It does not establish adaptation, emergent coordination, or open-ended evolution.

## Evidence and retrospective

- Release build succeeded and 7,010 headless assertions passed. All four files matched byte for byte across two full exports. Independent parsing reconciled 29,985 lifecycle records with final populations, checked parent links and control inheritance, and reconciled sampled nutrient grids.
- Across 24,000 simulated world-ticks, the largest absolute material and energy residuals were 9.10 × 10⁻¹³ and 6.02 × 10⁻¹⁰ abstract units respectively. Recharge and dissipated energy are both explicit model terms.
- The active branch's older spatial trace failed its own material check before this work. Catabolism had counted only the non-energy fraction as waste. The new code accounts for the entire catabolized material in that trace and keeps energy yield separate.
- The first pilot uses one trait and one environmental regime. The main scientific uncertainty is whether observed trait changes survive environmental transfer. The next sprint prioritizes replay integration, snapshot profiling, and the common-garden control. Unity rendering, calibration, strategic learning, and benchmark parity remain open.

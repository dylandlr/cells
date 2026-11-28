# Deep-time lineage experiment

Run from the repository root with Python 3.9 or later and a new output directory.

    python tools/run_deep_time.py artifacts/deep-time

Each of 24 paired worlds spans 3.5 billion scenario years. The assumed one generation/year, effective trait substitution rate of 1e-8 and neighbor replacement proposal rate of 5e-8 per patch per generation are illustrative. The simulator samples exponential waiting times to the next proposal, stopping at the requested horizon. A patch represents a locally dominant lineage. Substitutions alter its inherited motility trait. Successful colonists replace a neighbor. Patch optima alternate, and selection strength controls how strongly relative trait mismatch affects colonization success. Both arms receive identical proposal histories.

The default starts with 24 founders of motility 0.5. To seed with measured trait values from the detailed first world of the ecology pilot:

    python tools/run_deep_time.py artifacts/deep-time-seeded --frames artifacts/ecology-42000/frames.jsonl --frame-seed 42000 --frame-tick 500

Each selected living cell initializes one patch. This preserves the starting trait distribution. Spatial layout, demographic history, and ancestry before transfer are reset. The bundled results use default founders. The manifest and per-world summaries accompany this report. Rerunning produces timestamped transition histories for both arms of the first world. Replay begins with the ordered founder traits in the manifest.

Mean terminal absolute distance to local optimum was 0.2890 under neutral replacement and 0.2432 under biased replacement. This measures the effect of the assumed selection rule. Whole-system extinction, continuous cell physics, evolving body plans, speciation, and geological environmental change are outside this model. For biological interpretation the clock, turnover and substitution rates need independent calibration and sensitivity analysis.

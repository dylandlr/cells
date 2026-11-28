# Calibrating a clock against the spatial cells

Question: can a reduced stochastic clock reproduce the timing and number of persistent motility changes in unseen worlds of the same ecology?

Fit on world seeds 81100–81123 and evaluate once on 83100–83123. Each world runs for 500 ticks in both mutation conditions. Count a changed birth if the offspring or an unbroken chain of descendants with its exact motility value is alive 50 ticks later. Attribute the event to the birth window. Use births through tick 450 to allow complete follow-up. Budding parents can themselves survive the entire window. Distinct origins can share the same trait value. These counts measure short-term persistence. Fixation, adaptive benefit and novelty relative to the entire population would require different endpoints.

The fitted model uses the training mean for each successive 50-tick window as its expected count and samples exponential waiting times within that window. The baseline spreads the same expected total evenly across all windows. Predictions use only elapsed tick and the training rate. Each output row reports the held-out count, both expectations, and one stochastic realization. MAE compares expected counts with observations. Both models predict the same total by construction. The timing comparison is the meaningful test.

Held-out mutation-enabled runs contained 7,265 eligible births, 7,216 motility changes and 5,734 persistent trait origins. The prediction was 235.63 persistent changes per world against 238.92 observed. Window MAE fell from 14.63 to 4.33. High first-window counts reflect the starting conditions. Treating a later rate as stationary over geological time would require further evidence. The mutation-disabled controls yielded zero changed births. The predictor describes the spatial ecology's motility trait. Separate calibration is required for the digital pathways and learned policies. A physical generation duration in a specified organism and environment would be necessary to express these rates in calendar years.

Reproduce from the repository root using fresh output directories:

    dotnet run -c Release --project Tests/Headless/Cells.HeadlessChecks.csproj -- --ecology-pilot train 81100 24 500
    dotnet run -c Release --project Tests/Headless/Cells.HeadlessChecks.csproj -- --ecology-pilot holdout 83100 24 500
    python tools/calibrate_ecology_clock.py train holdout overlap

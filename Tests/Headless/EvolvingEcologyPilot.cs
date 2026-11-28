using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text.Json;
using Cells.Automata;

internal static class EvolvingEcologyPilot
{
    internal static void Run(string[] args)
    {
        if (args.Length != 5 || !int.TryParse(args[2], out int firstSeed) ||
            !int.TryParse(args[3], out int worlds) || worlds < 1 || worlds > 1000 ||
            (long)firstSeed + worlds - 1 > int.MaxValue ||
            !int.TryParse(args[4], out int ticks) || ticks < 1 || ticks > 100000)
            throw new ArgumentException("Usage: --ecology-pilot <new-output-dir> <first-seed> <worlds:1–1000> <ticks:1–100000>");

        string root = args[1];
        if (Directory.Exists(root) && Directory.EnumerateFileSystemEntries(root).Any())
            throw new IOException("Use an empty output directory to avoid mixing pilot runs.");
        Directory.CreateDirectory(root);
        using var summaries = File.CreateText(Path.Combine(root, "worlds.jsonl"));
        using var frames = File.CreateText(Path.Combine(root, "frames.jsonl"));
        using var lifecycle = File.CreateText(Path.Combine(root, "lifecycle.jsonl"));

        for (int index = 0; index < worlds; index++)
        foreach (bool mutate in new[] { false, true })
        {
            int seed = firstSeed + index;
            var world = new EvolvingEcologyV1(seed, mutate);
            void Event(string kind, EvolvingEcologyV1.Agent agent) =>
                Write(lifecycle, new { seed, mutate, world.Tick, kind, agent });

            foreach (var agent in world.Agents)
                Event("founder", agent);
            WriteFrame(frames, world, seed, mutate, index == 0);
            double maxMaterialError = 0, maxEnergyError = 0;
            int? extinctionTick = null;
            int peak = world.Agents.Count;
            for (int tick = 1; tick <= ticks; tick++)
            {
                world.Step(Event);
                peak = Math.Max(peak, world.Agents.Count);
                if (world.Agents.Count == 0 && extinctionTick == null)
                    extinctionTick = tick;
                maxMaterialError = Math.Max(maxMaterialError, Math.Abs(world.MaterialError));
                maxEnergyError = Math.Max(maxEnergyError, Math.Abs(world.EnergyError));
                if (tick % 10 == 0 || tick == ticks)
                    WriteFrame(frames, world, seed, mutate, index == 0);
            }
            Write(summaries, new
            {
                seed, mutate, finalPopulation = world.Agents.Count, peak, world.Births, world.Deaths,
                world.MaxGeneration, extinctionTick, maxMaterialError, maxEnergyError,
                founderLineages = world.Agents.Select(agent => agent.FounderId).Distinct().Count(),
                meanMotility = world.Agents.Count == 0 ? (double?)null : world.Agents.Average(agent => agent.Motility)
            });
        }

        using var manifest = File.CreateText(Path.Combine(root, "manifest.json"));
        Write(manifest, new
        {
            schema = "cells-ecology-pilot-v1", firstSeed, worlds, ticks, frameInterval = 10,
            gridSize = EvolvingEcologyV1.Size, founders = EvolvingEcologyV1.FounderCount,
            detailedFrameSeed = firstSeed, conditions = new[] { "mutation-disabled", "mutation-enabled" }
        });
    }

    private static void WriteFrame(TextWriter writer, EvolvingEcologyV1 world, int seed, bool mutate, bool detailed)
    {
        var nutrientGrid = detailed
            ? Enumerable.Range(0, EvolvingEcologyV1.Size * EvolvingEcologyV1.Size)
                .Select(index => world.NutrientAt(index % EvolvingEcologyV1.Size, index / EvolvingEcologyV1.Size))
                .ToArray()
            : null;
        Write(writer, new
        {
            seed, mutate, world.Tick, population = world.Agents.Count, world.Nutrient, world.Detritus,
            world.Biomass, world.StoredEnergy, world.Heat, world.Recharge, world.MaterialError, world.EnergyError,
            agents = detailed ? world.Agents : null, nutrientGrid
        });
    }

    private static void Write<T>(TextWriter writer, T row) => writer.WriteLine(JsonSerializer.Serialize(row));

    internal static int Check()
    {
        int checks = 0;
        void Verify(bool condition, string message)
        {
            if (!condition)
                throw new InvalidOperationException("Ecology test failed: " + message);
            checks++;
        }

        Verify(EvolvingEcologyV1.Apportion(3, 4, 2) == 1.5, "equal demands split depleted stock");
        Verify(EvolvingEcologyV1.Apportion(0, 0, 0) == 0, "zero demand and stock");
        var initial = new EvolvingEcologyV1(42000, false);
        var mutated = new EvolvingEcologyV1(42000, true);
        Verify(JsonSerializer.Serialize(initial.Agents) == JsonSerializer.Serialize(mutated.Agents),
            "paired arms have identical founders");
        foreach (bool mutate in new[] { false, true })
        {
            var world = new EvolvingEcologyV1(42000, mutate);
            var replay = new EvolvingEcologyV1(42000, mutate);
            var history = world.Agents.ToDictionary(agent => agent.Id);
            bool varied = false;
            for (int tick = 0; tick < 500; tick++)
            {
                world.Step((kind, agent) =>
                {
                    if (kind != "birth") return;
                    var parent = history[agent.ParentId];
                    Verify(parent.Id < agent.Id && parent.Generation + 1 == agent.Generation &&
                        parent.FounderId == agent.FounderId, "valid ancestry");
                    Verify(agent.Motility >= 0 && agent.Motility <= 1 &&
                        (mutate || agent.Motility == parent.Motility), "bounded inheritance");
                    varied |= agent.Motility != parent.Motility;
                    history.Add(agent.Id, agent);
                });
                replay.Step();
                Verify(world.Agents.All(agent => agent.Mass > 0 && agent.Energy > 0) &&
                    world.Nutrient >= 0 && world.Detritus >= 0 &&
                    Math.Abs(world.MaterialError) < 1e-8 && Math.Abs(world.EnergyError) < 1e-8,
                    "nonnegative inventories and conservation");
            }
            Verify(world.Births > 0 && world.Deaths > 0 && world.MaxGeneration >= 2 && varied == mutate,
                "lifecycle and mutation controls operate");
            Verify(world.Agents.Count == EvolvingEcologyV1.FounderCount + world.Births - world.Deaths,
                "population ledger closes");
            Verify(JsonSerializer.Serialize(world.Agents) == JsonSerializer.Serialize(replay.Agents) &&
                world.MaterialError == replay.MaterialError && world.EnergyError == replay.EnergyError &&
                world.Births == replay.Births && world.Deaths == replay.Deaths, "deterministic replay");
        }
        return checks;
    }
}

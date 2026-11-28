using System;
using System.Collections.Generic;

namespace Cells.Automata
{
    public sealed class EvolvingEcologyV1
    {
        public const int Size = 20;
        public const int FounderCount = 24;
        private const double FounderMass = 1;
        private const double FounderEnergy = 0.6;
        private const double DivisionMass = 2;
        private const double DivisionEnergy = 0.9;
        private const double MineralizationRate = 0.035;

        public sealed class Agent
        {
            public int Id { get; }
            public int ParentId { get; }
            public int FounderId { get; }
            public int Generation { get; }
            public double Motility { get; }
            public int X { get; internal set; }
            public int Y { get; internal set; }
            public double Mass { get; internal set; }
            public double Energy { get; internal set; }

            internal Agent(int id, int x, int y, double motility, double mass, double energy, Agent parent)
            {
                Id = id;
                ParentId = parent?.Id ?? -1;
                FounderId = parent?.FounderId ?? id;
                Generation = parent == null ? 0 : parent.Generation + 1;
                X = x;
                Y = y;
                Motility = motility;
                Mass = mass;
                Energy = energy;
            }
        }

        private double[,] nutrient = new double[Size, Size];
        private double[,] diffusion = new double[Size, Size];
        private readonly double[,] detritus = new double[Size, Size];
        private readonly double[,] demand = new double[Size, Size];
        private readonly List<Agent> agents = new List<Agent>();
        private readonly int seed;
        private readonly bool mutate;
        private int nextId;
        private double heat;
        private double recharge;
        private readonly double initialMaterial;
        private readonly double initialEnergy;

        public IReadOnlyList<Agent> Agents { get; }
        public int Tick { get; private set; }
        public int Births { get; private set; }
        public int Deaths { get; private set; }
        public int MaxGeneration { get; private set; }
        public double Nutrient { get; private set; }
        public double Detritus { get; private set; }
        public double Biomass { get; private set; }
        public double StoredEnergy { get; private set; }
        public double Heat => heat;
        public double Recharge => recharge;
        public double NutrientAt(int x, int y) => nutrient[x, y];
        public double MaterialError { get; private set; }
        public double EnergyError { get; private set; }

        public EvolvingEcologyV1(int seed, bool mutate)
        {
            this.seed = seed;
            this.mutate = mutate;
            Agents = agents.AsReadOnly();
            for (int x = 0; x < Size; x++)
            for (int y = 0; y < Size; y++)
                nutrient[x, y] = 0.25 + 3 * Math.Pow(Sample(seed, 0, x * Size + y, 1), 5);

            for (int id = 0; id < FounderCount; id++)
            {
                int x = (int)(Sample(seed, 0, id, 2) * Size);
                int y = (int)(Sample(seed, 0, id, 3) * Size);
                double motility = 0.15 + 0.7 * Sample(seed, 0, id, 4);
                agents.Add(new Agent(nextId++, x, y, motility, FounderMass, FounderEnergy, null));
            }
            Nutrient = Sum(nutrient);
            Biomass = FounderCount * FounderMass;
            StoredEnergy = FounderCount * FounderEnergy;
            initialMaterial = Nutrient + Biomass;
            initialEnergy = Nutrient + StoredEnergy;
        }

        public void Step(Action<string, Agent> onLifecycle = null)
        {
            Tick++;
            CellFieldV01.Diffuse(nutrient, diffusion, 0.08);
            (nutrient, diffusion) = (diffusion, nutrient);
            for (int x = 0; x < Size; x++)
            for (int y = 0; y < Size; y++)
            {
                double recycled = detritus[x, y] * MineralizationRate;
                detritus[x, y] -= recycled;
                nutrient[x, y] += recycled;
                recharge += recycled;
            }

            Array.Clear(demand, 0, demand.Length);
            foreach (var agent in agents)
            {
                Move(agent);
                demand[agent.X, agent.Y] += UptakeDemand(agent);
            }

            var births = new List<Agent>();
            foreach (var agent in agents)
            {
                int x = agent.X, y = agent.Y;
                double uptake = Apportion(nutrient[x, y], demand[x, y], UptakeDemand(agent));
                agent.Mass += uptake * 0.55;
                detritus[x, y] += uptake * 0.45;
                agent.Energy += uptake * 0.75;
                heat += uptake * 0.25;

                Spend(agent, 0.021 + agent.Mass * 0.005);
                if (agent.Energy <= 0)
                {
                    detritus[x, y] += agent.Mass;
                    Deaths++;
                    onLifecycle?.Invoke("death", agent);
                }
                else if (agent.Mass >= DivisionMass && agent.Energy >= DivisionEnergy)
                {
                    Spend(agent, 0.12);
                    agent.Mass *= 0.5;
                    agent.Energy *= 0.5;
                    double offset = mutate ? (Sample(seed, Tick, agent.Id, 7) - 0.5) * 0.24 : 0;
                    double motility = Math.Max(0, Math.Min(1, agent.Motility + offset));
                    var child = new Agent(nextId++, x, y, motility, agent.Mass, agent.Energy, agent);
                    births.Add(child);
                    Births++;
                    MaxGeneration = Math.Max(MaxGeneration, child.Generation);
                    onLifecycle?.Invoke("birth", child);
                }
            }
            agents.RemoveAll(agent => agent.Energy <= 0);
            agents.AddRange(births);

            for (int x = 0; x < Size; x++)
            for (int y = 0; y < Size; y++)
                nutrient[x, y] -= Math.Min(nutrient[x, y], demand[x, y]);

            double food = Sum(nutrient), biomass = 0, stored = 0;
            foreach (var agent in agents)
            {
                biomass += agent.Mass;
                stored += agent.Energy;
            }
            Nutrient = food;
            Detritus = Sum(detritus);
            Biomass = biomass;
            StoredEnergy = stored;
            MaterialError = Nutrient + Detritus + Biomass - initialMaterial;
            EnergyError = Nutrient + StoredEnergy + heat - recharge - initialEnergy;
            double energyTolerance = 1e-10 * (initialEnergy + recharge);
            if (Math.Abs(MaterialError) > 1e-10 * initialMaterial || Math.Abs(EnergyError) > energyTolerance)
                throw new InvalidOperationException("Ecology ledger failed at tick " + Tick);
        }

        internal static double Apportion(double stock, double totalDemand, double request)
        {
            return totalDemand > stock ? stock * (request / totalDemand) : request;
        }

        private static double UptakeDemand(Agent agent) => 0.16 - 0.1 * agent.Motility;

        private void Move(Agent agent)
        {
            const double cost = 0.012;
            if (agent.Energy <= cost || Sample(seed, Tick, agent.Id, 5) >= agent.Motility)
                return;

            int direction = (int)(Sample(seed, Tick, agent.Id, 6) * 4);
            int bestX = agent.X, bestY = agent.Y;
            double best = -1;
            for (int offset = 0; offset < 4; offset++)
            {
                int index = (direction + offset) % 4;
                int x = agent.X + (index == 0 ? 1 : index == 1 ? -1 : 0);
                int y = agent.Y + (index == 2 ? 1 : index == 3 ? -1 : 0);
                if (x < 0 || x >= Size || y < 0 || y >= Size || nutrient[x, y] <= best)
                    continue;

                best = nutrient[x, y];
                bestX = x;
                bestY = y;
            }
            agent.X = bestX;
            agent.Y = bestY;
            Spend(agent, cost);
        }

        private void Spend(Agent agent, double cost)
        {
            double paid = Math.Min(agent.Energy, cost);
            agent.Energy -= paid;
            heat += paid;
        }

        private static double Sum(double[,] field)
        {
            double sum = 0;
            foreach (double value in field)
                sum += value;
            return sum;
        }

        // Keyed draws isolate movement and mutation and avoid iteration-order RNG effects.
        private static double Sample(int seed, int tick, int id, int channel)
        {
            unchecked
            {
                ulong value = ((ulong)(uint)seed << 32) | (uint)tick;
                value += 0x9E3779B97F4A7C15UL * (1 + ((ulong)(uint)id << 3) + (uint)channel);
                value = (value ^ (value >> 30)) * 0xBF58476D1CE4E5B9UL;
                value = (value ^ (value >> 27)) * 0x94D049BB133111EBUL;
                value ^= value >> 31;
                return (value >> 11) * (1.0 / (1UL << 53));
            }
        }
    }
}

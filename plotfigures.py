from tournament_experiment_GUI import TournamentSim
from genetics_experiment_GUI import Genetic_Sim

if __name__ == "__main__":
    # figures for own strategies tournament
    sim = TournamentSim()
    sim.rounds = 200
    sim.self_play = True
    sim.random_seed = 1
    sim.plot_stategy_scores_per_round()

    # figures genetics experiment
    sim = Genetic_Sim()

    # example plot from document
    sim.generations = 100
    sim.measurements = 1
    sim.mutation_rate_lo = 0.2
    sim.mutation_rate_hi = 0.3
    sim.mutation_rate_steps = 1
    sim.seed = 1
    sim.reset()
    while not sim.step():
        pass
    genetic_rule_table = sim.save_generation_plot("example.png")
    print(f"Highest scoring rule table for the mutation rate 0.2: {genetic_rule_table}")

    sim.generations = 200
    sim.measurements = 25
    sim.mutation_rate_lo = 0.0
    sim.mutation_rate_hi = 0.5
    sim.mutation_rate_steps = 25
    sim.seed = 1
    sim.reset()
    while not sim.step():
        pass
    sim.save_generation_plot("generations.png")

    # Tournament including the genetic algorithm
    sim = TournamentSim()
    sim.rounds = 200
    sim.self_play = True
    sim.random_seed = 1
    sim.plot_stategy_scores_per_round(genetic_rule_table)
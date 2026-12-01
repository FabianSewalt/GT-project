import matplotlib.pyplot as plt
import numpy as np
from genetics_experiment_GUI import Genetic_Sim
from experiment_GUI import TournamentSim
from start import game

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
    sim.mutation_rate_lo = 0.02
    sim.mutation_rate_hi = 0.3
    sim.mutation_rate_steps = 1
    sim.reset()
    while not sim.step():
        pass
    sim.save_generation_plot("example.png")

    sim.generations = 200
    sim.measurements = 25
    sim.mutation_rate_lo = 0.0
    sim.mutation_rate_hi = 0.5
    sim.mutation_rate_steps = 25
    sim.reset()
    while not sim.step():
        pass
    sim.save_generation_plot("generations.png")
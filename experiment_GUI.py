import numpy as np
from pyics import GUI, Model
from start import game
import random


class TournamentSim(Model):
    def __init__(self):
        Model.__init__(self)

        self.make_param("rounds", 200)
        self.make_param("self_play", True)
        self.make_param("random_seed", 1)

    def reset(self):
        self.t = 0 # rounds played so far
        self.strategies = game().all_strats_list()
        self.matches = []

        for i, strat_A in enumerate(self.strategies):
            for j, strat_B in enumerate(self.strategies):
                if i > j or (i == j and self.self_play):
                    match = game()
                    match.set_playerA_strategy(strat_A)
                    match.set_playerB_strategy(strat_B)
                    match.set_random_seed(self.random_seed)
                    self.matches.append(match)

    def step(self):
        if self.t >= self.rounds:
            return True

        for match in self.matches:
            match.do_one_game() # one round in every match up
        self.t += 1

        return self.t >= self.rounds # return True or False based on wether we are done

    def average_scores(self):
        totals = {strat: 0 for strat in self.strategies}
        for match in self.matches:
            points_A, points_B = match.get_points()
            totals[match.playerA_strategy] += points_A
            # only adding points of B if A is not B, prevents double adding points when A plays against A 
            if match.playerA_strategy != match.playerB_strategy:
                totals[match.playerB_strategy] += points_B

        if self.self_play:
            n_opponents = len(self.strategies)
        else:
            n_opponents = len(self.strategies) - 1
        rounds_played = max(self.t, 1) # avoid dividing by 0 before round 1

        avg_scores = {}
        for strat in self.strategies:
            avg_scores[strat] = totals[strat] / (n_opponents * rounds_played)
        return avg_scores

    def draw(self):
        import matplotlib.pyplot as plt

        scores = self.average_scores()
        # sort the strats on scores from low to high
        ranking = sorted(scores, key=scores.get)

        plt.cla()
        plt.barh(ranking, [scores[strat] for strat in ranking])
        plt.xlim(0, 5)
        plt.xlabel("average points per round")
        plt.title(f"round {self.t} / {self.rounds}")
        plt.tight_layout()

    def plot_stategy_scores_per_round(self):
        # code that plots game length on x-axis, average points per game for strategy x when playing against all other strategies on y-axis (for every strategy)
        import matplotlib.pyplot as plt

        all_strats = game().all_strats_list()

        game_lengths = np.arange(1, 300, 1)

        # results[strat] = list of total points, one entry per game length
        results = {strat: [] for strat in all_strats}

        for game_len in game_lengths:
            points_dict = {}
            for strat in all_strats:
                points_dict[strat] = 0
            for i, stratA in enumerate(all_strats):
                for j, stratB in enumerate(all_strats):
                    # playing every strat against every other strat once (and itself if self play is true)
                    if i > j or (i == j and self.self_play):
                        match = game()
                        match.set_playerA_strategy(stratA)
                        match.set_playerB_strategy(stratB)
                        for x in range(game_len):
                            match.do_one_game()
                        
                        Apoints, Bpoints = match.get_points()
                        points_dict[stratA] += Apoints
                        points_dict[stratB] += Bpoints

            for strat in all_strats:
                # we divide by (len(all_strats)-1)*game_len to get the average number of points a strategy earns per game
                results[strat].append(points_dict[strat] / ((len(all_strats)-1)*game_len))

        for strat in all_strats:
            plt.plot(game_lengths, results[strat], label=strat)
        plt.xlabel("game length (rounds)")
        plt.ylabel("average points per round")
        plt.legend(fontsize=7)
        plt.show()


if __name__ == "__main__":
    sim = TournamentSim()
    sim.plot_stategy_scores_per_round()
    cx = GUI(sim)
    cx.start()
import random

import numpy as np
from pyics import GUI, Model
from start import cooperate, defect, game

C, D = cooperate, defect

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

    def plot_stategy_scores_per_round(self, genetic_strat=None):
        import matplotlib.pyplot as plt

        random.seed(self.random_seed)

        # name and strategy that the game plays, for the hand-made ones these are the same
        strategies = {name: name for name in game().all_strats_list()}
        if genetic_strat is not None:
            strategies['genetic_strategy'] = genetic_strat
        names = list(strategies)

        if self.self_play:
            n_opponents = len(names)
        else:
            n_opponents = len(names) - 1

        game_lengths = np.arange(1, 300, 1)
        results = {name: [] for name in names}

        for game_len in game_lengths:
            points_dict = {name: 0 for name in names}
            for i, nameA in enumerate(names):
                for j, nameB in enumerate(names):
                    if i > j or (i == j and self.self_play):
                        match = game()
                        match.set_playerA_strategy(strategies[nameA])
                        match.set_playerB_strategy(strategies[nameB])
        
                        for x in range(game_len):
                            match.do_one_game()

                        Apoints, Bpoints = match.get_points()
                        points_dict[nameA] += Apoints
                        if i != j:
                            points_dict[nameB] += Bpoints

            for name in names:
                results[name].append(points_dict[name] / (n_opponents * game_len))

        for name in names:
            plt.plot(game_lengths, results[name], label=name)
        plt.xlabel("game length (rounds)")
        plt.ylabel("average points per round")
        plt.legend(fontsize=7)
        if genetic_strat:
            plt.savefig("tournament with evolved strategy.png")
        plt.show()


if __name__ == "__main__":
    sim = TournamentSim()
    genetic_strat = {
    # (self t-1, other t-1, self t-2, other t-2): move at t
    (None, None, None, None): C,
    (C, C, None, None):       C,
    (C, D, None, None):       C,
    (D, C, None, None):       C,
    (D, D, None, None):       D,
    (C, C, C, C):             D,
    (C, C, C, D):             D,
    (C, C, D, C):             D,
    (C, C, D, D):             C,
    (C, D, C, C):             C,
    (C, D, C, D):             C,
    (C, D, D, C):             C,
    (C, D, D, D):             D,
    (D, C, C, C):             D,
    (D, C, C, D):             D,
    (D, C, D, C):             D,
    (D, C, D, D):             C,
    (D, D, C, C):             D,
    (D, D, C, D):             C,
    (D, D, D, C):             D,
    (D, D, D, D):             C,
}

    sim.plot_stategy_scores_per_round(genetic_strat)
    cx = GUI(sim)
    cx.start()
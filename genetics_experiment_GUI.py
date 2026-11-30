from pyics import Model, GUI
import numpy as np
import start
from genetics import encode_to_rule_table, find_fittest_original, find_fittest_relative, crossover, mutation

class Genetic_Sim(Model):
    def __init__(self):
        Model.__init__(self)

        self.make_param("generations", 100)
        self.make_param("measurements", 10)
        self.make_param("mutation_rate_lo", 0.02)
        self.make_param("mutation_rate_hi", 0.05)
        self.make_param("mutation_rate_steps", 5)
        self.rule_table = {}
        self.game = start.game()

    def reset(self):
        self.t = 0
        self.mutation_rates = np.linspace(self.mutation_rate_lo, self.mutation_rate_hi, self.mutation_rate_steps)
        self.max_score = {mr: {t: [] for t in range(self.generations)} for mr in self.mutation_rates}
        for mutation_rate in self.max_score:
            self.rule_table[mutation_rate] = encode_to_rule_table(self.game)

    def reset_rule_table(self):
        for mutation_rate in self.max_score:
            self.rule_table[mutation_rate] = encode_to_rule_table(self.game)

    def mean_and_std_tolist(self):
        mean_list = {mr: [] for mr in self.mutation_rates}
        stderr_list = {mr: [] for mr in self.mutation_rates}
        for mutation_rate in self.mutation_rates:
            for time in self.max_score[mutation_rate]:
                if len(self.max_score[mutation_rate][time]) > 0:
                    mean_list[mutation_rate].append(np.mean(self.max_score[mutation_rate][time]))
                    stderr_list[mutation_rate].append(np.std(self.max_score[mutation_rate][time])/(self.t // self.generations))
        return mean_list, stderr_list

    def find_stable_length(self):
        mean, _ = self.mean_and_std_tolist()
        longest_stable = {}
        for mutation_rate in self.mutation_rates:
            mean_list = mean[mutation_rate]
            i = 1
            while mean_list[-i] == max(mean_list):
                i += 1
            longest_stable[mutation_rate] = (i - 1 )
        return longest_stable
    
    def save_max_score_results(self):
        import matplotlib
        import matplotlib.pyplot as plt

        mean, _ = self.mean_and_std_tolist()
        max_scores = [max(mean[mr]) for mr in self.mutation_rates]

        fig, ax = plt.subplots()
        ax.plot(self.mutation_rates, max_scores, marker="o")
        ax.set_xlabel("mutation rate")
        ax.set_ylabel("max mean score")
        fig.tight_layout()
        plt.show()
        fig.savefig("max_score_results_genetics.png")
        plt.close(fig)

    def save_stable_length_results(self):
        import matplotlib
        import matplotlib.pyplot as plt

        stable = self.find_stable_length()
        lengths = [stable[mr] for mr in self.mutation_rates]

        fig, ax = plt.subplots()
        ax.plot(self.mutation_rates, lengths , marker="o")
        ax.set_xlabel("mutation rate")
        ax.set_ylabel("max score stability")
        fig.tight_layout()
        plt.show()
        fig.savefig("stable_length_results_genetics.png")
        plt.close(fig)

    def step(self):
        if self.t >= self.generations * self.measurements:
            return True
        if self.t % self.generations == 0:
            self.reset_rule_table()

        for mutation_rate in self.max_score:
            if self.t % self.generations > 0:
                # Score based on how strong compared to the original the rule_table is to find point of convergence
                fittest, scores = find_fittest_original(self.game, self.rule_table[mutation_rate], steps=200)
            else:
                # Since the rule table is still the original, it should be based against itself
                fittest, scores = find_fittest_relative(self.game, self.rule_table[mutation_rate], steps=200)

            # Step 3. Crossover
            self.rule_table[mutation_rate] = crossover(fittest, self.rule_table[mutation_rate], gen=self.t % self.generations)

            # Step 4. Mutation
            self.rule_table[mutation_rate] = mutation(self.rule_table[mutation_rate], mutation_rate=mutation_rate)

            self.max_score[mutation_rate][self.t % self.generations].append(max(scores))
        self.t += 1
        if self.t >= self.generations * self.measurements:
            if self.measurements > 1:
                self.save_max_score_results()
                self.save_stable_length_results()
            return True
        return False
    def draw(self):
        import matplotlib.pyplot as plt

        mean, stderr = self.mean_and_std_tolist()
        plt.cla()

        for mutation_rate in self.mutation_rates:
            plt.errorbar([i for i in range(len(mean[mutation_rate]))], mean[mutation_rate], yerr=stderr[mutation_rate], label=f"mutation rate: {mutation_rate}")
        if len(self.mutation_rates) < 10:
            plt.legend()
        plt.xlim(0, self.generations)
        plt.ylim(350, 420)
        plt.ylabel("highest point-earning rule table score")
        plt.xlabel("rule table generation")
        plt.tight_layout()
    def save_generation_plot(self, name):
        import matplotlib.pyplot as plt
        self.draw()
        plt.savefig(name)
        plt.show()
        plt.close()
if __name__ == "__main__":
    sim = Genetic_Sim()
    cx = GUI(sim)
    cx.start()
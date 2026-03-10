# cs581_P02_A20597307 - Irma Modzgvrishvili

import pandas as pd
import math
import random
import time
import sys
import os

# command line arguments validation
if len(sys.argv) != 4:
    print("ERROR: Not enough or too many input arguments.")
    sys.exit()

filename = sys.argv[1]

try:
    K = int(sys.argv[2])
    Pm = float(sys.argv[3])
except ValueError:
    print("ERROR: P1 and P2 must be numerical values.")
    sys.exit()

if K <= 0:
    print("ERROR: P1 (initial iterations) must be > 0.")
    sys.exit()

if not (0 < Pm <= 1):
    print("ERROR: P2 (mutation probability) must be within (0,1].")
    sys.exit()

# Load CSV File
campus = pd.read_csv(
    filename,
    header=None,
    names=["STATE", "X", "Y"]
)

# Use STATE as index
campus.set_index("STATE", inplace=True)

# Initial label is the first graph node label/line in the input CSV file
INITIAL_LABEL = campus.index[0]

# Straight line distances between states
def get_strline_dist(s1, s2):
    x1, y1 = campus.loc[s1, "X"], campus.loc[s1, "Y"]
    x2, y2 = campus.loc[s2, "X"], campus.loc[s2, "Y"]
    return math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)

# Path cost function
def calculate_total_cost(path):
    total = 0.0
    for i in range(len(path) - 1):
        total += get_strline_dist(path[i], path[i + 1])
    total += get_strline_dist(path[-1], path[0])  # return to start
    return total

def fitness_of(path):
    cost = calculate_total_cost(path)
    return 1.0 / (cost)

# Permutation tour starting with INITIAL_LABEL
def make_random_individual(nodes):
    rest = [n for n in nodes if n != INITIAL_LABEL]
    random.shuffle(rest)
    return [INITIAL_LABEL] + rest

#Select one individual index using roulette wheel
def roulette_select(population, fitnesses):
    total_fitness = sum(fitnesses)
    pick = random.uniform(0, total_fitness)
    current = 0
    for i, fitness in enumerate(fitnesses):
        current += fitness
        if current > pick:
            return population[i]
    return population[-1]

def crossover(p1, p2):
    size = len(p1)
    a, b = sorted(random.sample(range(1, size), 2))
    
    child = [None] * size
    child[a:b] = p1[a:b] # Copy segment from parent 1
    
    # Fill remaining from parent 2
    p2_remaining = [item for item in p2 if item not in child]
    
    # Fill slots around the segment
    pointer = 0
    for i in range(size):
        if child[i] is None:
            child[i] = p2_remaining[pointer]
            pointer += 1
            
    child[0] = INITIAL_LABEL
    return child


def mutate_swap(individual, pm):
    child = individual[:]
    if random.random() < pm:
        idx1, idx2 = random.sample(range(1, len(child)), 2)
        child[idx1], child[idx2] = child[idx2], child[idx1]
    return child

def mutate_inversion(individual, pm):
    child = individual[:]
    if random.random() < pm:
        idx1, idx2 = sorted(random.sample(range(1, len(child)), 2))
        child[idx1:idx2+1] = reversed(child[idx1:idx2+1])
    return child

# GA algorithms
def ga_tsp(K, Pm, crossover_func, mutation_func, N=20):
    start_time = time.time()
    nodes = list(campus.index)

    population = [make_random_individual(nodes) for _ in range(N)]

    best_path = list(population[0])
    best_cost = calculate_total_cost(best_path)
    initial_path = list(best_path)

    for i in range(K):
        fitnesses = [fitness_of(ind) for ind in population]
        new_population = []

        while len(new_population) < N:
            parent1 = roulette_select(population, fitnesses)
            parent2 = roulette_select(population, fitnesses)

            child1 = crossover_func(parent1, parent2)
            child2 = crossover_func(parent2, parent1)

            child1 = mutation_func(child1, Pm)
            child2 = mutation_func(child2, Pm)

            new_population.extend([child1, child2])

        population = new_population[:N]

        for ind in population:
            cost = calculate_total_cost(ind)
            if cost < best_cost:
                best_cost = cost
                best_path = list(ind)

    execution_time = time.time() - start_time
    return initial_path, best_path, K, execution_time, best_cost


# Save solution to a file
def save_solution(input_filename, final_cost, tour_cycle):
    base = os.path.splitext(input_filename)[0]
    out_name = f"{base}_SOLUTION_GA.csv"

    with open(out_name, "w", newline="") as f:
        f.write(f"{final_cost:.2f}\n")
        for label in tour_cycle:
            f.write(f"{label}\n")

    return out_name


# Report results on screen 

def report_and_save(K, Pm, ga_version):
    crossover_func = crossover

    if ga_version == "GA1":
        mutation_func = mutate_swap
    elif ga_version == "GA2":
        mutation_func = mutate_inversion
    else:
        print("ERROR: ga_version must be 'GA1' or 'GA2'.")
        sys.exit()

    init_path, final_path, iterations, exec_time, final_cost = ga_tsp(
        K, Pm, crossover_func=crossover_func, mutation_func=mutation_func
    )

    init_cycle = init_path + [init_path[0]]
    final_cycle = final_path + [final_path[0]]

    print("Modzgvrishvili, Irma, A20597307 solution:")
    print(f"Initial state: {INITIAL_LABEL}")
    print()
    print("Genetic Algorithm:")
    print(f"Command Line Parameters: {filename} {K} {Pm}")
    print(f"Initial solution: {', '.join(init_cycle)}")
    print(f"Final solution: {', '.join(final_cycle)}")
    print(f"Number of iterations: {iterations}")
    print(f"Execution time: {exec_time:.4f} seconds")
    print(f"Complete path cost: {final_cost:.2f}")

    out_file = save_solution(filename, final_cost, final_cycle)
    return out_file

# Temprorary experiment function
def ga_tsp_experiment(K, Pm, crossover_func, mutation_func, N=20):
    start_time = time.time()
    nodes = list(campus.index)

    population = [make_random_individual(nodes) for _ in range(N)]

    best_cost = calculate_total_cost(population[0])
    fitness_history = []

    for _ in range(K):
        fitnesses = [fitness_of(ind) for ind in population]
        new_population = []

        while len(new_population) < N:
            parent1 = roulette_select(population, fitnesses)
            parent2 = roulette_select(population, fitnesses)

            child1 = crossover_func(parent1, parent2)
            child2 = crossover_func(parent2, parent1)

            child1 = mutation_func(child1, Pm)
            child2 = mutation_func(child2, Pm)

            new_population.extend([child1, child2])

        population = new_population[:N]

        current_best_cost = min(calculate_total_cost(ind) for ind in population)
        if current_best_cost < best_cost:
            best_cost = current_best_cost

        fitness_history.append(1.0 / best_cost)

    execution_time = time.time() - start_time
    return best_cost, execution_time, fitness_history


def run_experiment_set(ga_version, runs=5):
    k_values = [100, 1000, 10000]
    p2_values = [0.01, 0.05, 0.07]

    crossover_func = crossover

    if ga_version == "GA1":
        mutation_func = mutate_swap
        mutation_name = "swap"
    elif ga_version == "GA2":
        mutation_func = mutate_inversion
        mutation_name = "inversion"
    else:
        print("ERROR: ga_version must be 'GA1' or 'GA2'.")
        sys.exit()

    summary_rows = []

    for K_val in k_values:
        for Pm_val in p2_values:
            print(f"\nRunning {ga_version} ({mutation_name}) | P1={K_val} | P2={Pm_val}")

            costs = []
            times = []
            histories = []

            for run_id in range(1, runs + 1):
                print(f"   repetition {run_id}/{runs}")

                final_cost, exec_time, fitness_history = ga_tsp_experiment(
                    K=K_val,
                    Pm=Pm_val,
                    crossover_func=crossover_func,
                    mutation_func=mutation_func,
                    N=20
                )

                costs.append(final_cost)
                times.append(exec_time)
                histories.append(fitness_history)

            min_trace = []
            avg_trace = []
            max_trace = []

            for i in range(K_val):
                vals = [hist[i] for hist in histories]
                min_trace.append(min(vals))
                avg_trace.append(sum(vals) / runs)
                max_trace.append(max(vals))

            # save summary row
            summary_row = {
                "Mutation": mutation_name,
                "P1": K_val,
                "P2": Pm_val,
                "Min_Path_Cost": round(min(costs), 2),
                "Max_Path_Cost": round(max(costs), 2),
                "Avg_Path_Cost": round(sum(costs) / runs, 2),
                "Min_Time": round(min(times), 4),
                "Max_Time": round(max(times), 4),
                "Avg_Time": round(sum(times) / runs, 4)
            }
            summary_rows.append(summary_row)

            # save one plot for this P1-P2 combination
            plot_specific_experiment(
                mutation_name=mutation_name,
                K=K_val,
                Pm=Pm_val,
                min_trace=min_trace,
                avg_trace=avg_trace,
                max_trace=max_trace
            )

    df = pd.DataFrame(summary_rows)
    df = df.sort_values(by=["P2", "P1"]).reset_index(drop=True)

    output_csv = f"{ga_version}_{mutation_name}_experiment_results.csv"
    df.to_csv(output_csv, index=False)

    return df

def plot_specific_experiment(mutation_name, K, Pm, min_trace, avg_trace, max_trace):
    import matplotlib.pyplot as plt

    iterations = list(range(1, K + 1))

    plt.figure(figsize=(10, 6))
    plt.plot(iterations, min_trace, label="Min Fitness")
    plt.plot(iterations, avg_trace, label="Average Fitness")
    plt.plot(iterations, max_trace, label="Max Fitness")

    plt.xlabel("Iteration")
    plt.ylabel("Fitness (1 / cost)")
    plt.title(f"GA ({mutation_name} mutation), P1={K}, P2={Pm}")
    plt.legend()
    plt.grid(True)

    safe_pm = str(Pm).replace(".", "_")
    plot_file = f"GA_{mutation_name}_P1_{K}_P2_{safe_pm}.png"
    plt.savefig(plot_file, bbox_inches="tight")
    plt.close()

def run_specific_experiment(K, Pm, ga_version, runs=5):
    crossover_func = crossover

    if ga_version == "GA1":
        mutation_func = mutate_swap
        mutation_name = "swap"
    elif ga_version == "GA2":
        mutation_func = mutate_inversion
        mutation_name = "inversion"
    else:
        print("ERROR: ga_version must be 'GA1' or 'GA2'.")
        sys.exit()

    costs = []
    times = []
    histories = []

    for run_id in range(1, runs + 1):
        print(f"Running {ga_version} | P1={K} | P2={Pm} | repetition {run_id}/{runs}")

        final_cost, exec_time, fitness_history = ga_tsp_experiment(
            K=K,
            Pm=Pm,
            crossover_func=crossover_func,
            mutation_func=mutation_func,
            N=20
        )

        costs.append(final_cost)
        times.append(exec_time)
        histories.append(fitness_history)

    # Build min, avg, max fitness traces
    min_trace = []
    avg_trace = []
    max_trace = []

    for i in range(K):
        values_at_i = [hist[i] for hist in histories]
        min_trace.append(min(values_at_i))
        avg_trace.append(sum(values_at_i) / runs)
        max_trace.append(max(values_at_i))

    summary_row = {
        "Mutation": mutation_name,
        "P1": K,
        "P2": Pm,
        "Min_Path_Cost": round(min(costs), 2),
        "Max_Path_Cost": round(max(costs), 2),
        "Avg_Path_Cost": round(sum(costs) / runs, 2),
        "Min_Time": round(min(times), 4),
        "Max_Time": round(max(times), 4),
        "Avg_Time": round(sum(times) / runs, 4)
    }

    return summary_row, min_trace, avg_trace, max_trace


def save_experiment_summary(summary_row, output_file="GA_experiment_summary.csv"):
    df = pd.DataFrame([summary_row])
    df.to_csv(output_file, index=False)
    return df


out_file = report_and_save(K, Pm, ga_version="GA1")
#if __name__ == "__main__":
#   df = run_experiment_set(ga_version="GA1", runs=5)
#    print(df.to_string(index=False))
    
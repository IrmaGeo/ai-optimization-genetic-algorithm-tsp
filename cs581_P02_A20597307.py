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
    P1 = float(sys.argv[2])   # number of iterations K
    P2 = float(sys.argv[3])   # mutation probability Pm value
except ValueError:
    print("ERROR: P1 and P2 must be numerical values.")
    sys.exit()

K = int(P1)
Pm = float(P2)

if K <= 0:
    print("ERROR: P1 (initial iterations) must be > 0.")
    sys.exit()

if not (0< Pm <= 1):
    print("ERROR: P2 (mutation probability) must be within [0,1].")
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
    return 1.0 / (cost + 1e-9)

# Permutation tour starting with INITIAL_LABE
def make_random_individual(list):
    rest = [n for n in list if n != INITIAL_LABEL]
    random.shuffle(rest)
    return [INITIAL_LABEL] + rest

#Select one individual index using roulette wheel
def roulette_select(population, fitnesses):
    '''
    implement selection
    '''
    return len(population) - 1

def ordered_crossover(parent1, parent2):
    """
    OX crossover on permutation part (excluding index 0).
    Pc is assumed 1 (always crossover).
    """
    child=[]
    return [INITIAL_LABEL] + child

def mutate_swap(individual, pm):
    """Swap mutation on indices excluding 0."""

    return individual

# GA algorithm
def ga_tsp(K, Pm):
  
    start_time=time.time()
    nodes = list(campus.index)
    remaining = nodes[1:] 
    random.shuffle(remaining)
    current_path = [INITIAL_LABEL] + remaining

    current_cost = calculate_total_cost(current_path)
    initial_path = list(current_path)

    best_path = list(current_path)
    best_cost = current_cost

    iterations_completed=0

    for i in range(K):
        iterations_completed = i + 1
        '''
               Algorithm Parameters [SPECIFY WHAT IS NOT GIVEN BELOW]:
            Genetic Algorithm parameters are:
            	Individual representation (it does not need to be binary):
            	Population size N = 
            	Fitness function:
            	Selection mechanism: Roulette Wheel,
            	Probability of crossover: Pc = 1,
            	Crossover mechanism: 
            Probability of mutation: Pm = P2,
            Termination condition: number of iterations > K = P1.

                '''

        
    
    execution_time=time.time()-start_time
    return initial_path, best_path, iterations_completed, execution_time, best_cost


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

def report_and_save(K, Pm):
    init_p, final_p, iters, exec_t, final_cost = ga_tsp(K, Pm)

    # Convert internal tours to cycle and saving
    init_cycle = init_p + [init_p[0]]
    final_cycle = final_p + [final_p[0]]

    print("Modzgvrishvili, Irma, A20597307 solution:")
    print(f"Initial graph node: {INITIAL_LABEL}")

    print("\nGenetic Algorithm:")
    print(f"Command Line Parameters: {filename} {P1} {P2}")

    print(f"\nInitial solution: {', '.join(init_cycle)}")
    print(f"Final solution: {', '.join(final_cycle)}")

    print(f"\nNumber of iterations: {iters}")
    print(f"Execution time: {exec_t:.4f} seconds")
    print(f"Complete path cost: {final_cost:.2f}")

    out_file = save_solution(filename, final_cost, final_cycle)

    return out_file

# Execution

out_file = report_and_save(K, Pm)

import networkx as nx
import enum_algorithms
import random
import matplotlib.pyplot as plt
from utils import visualize_g, randomize_graph, add_weights, randomize_st, gen_all_possible_st,find_non_minimal_st_sep
from itertools import combinations
from more_itertools import locate
import time
import math

def bail(g):
    nx.write_gml(g, "last_g.gml")  # save for next time
    print("graph saved to file: last_g.gml")
    end = time.time()
    print(f'Run time: {end - start} seconds')
    exit(-1)

# Find the (unique) important seperator with size smaller or equal to k, given the set of all separators as list
# Note that important is defined with respect to s
def find_important_minimal(sep, g, k):
    if len(sep) == 1:
        return sep
    else:
        important_list = []
        for sep1 in sep:
            is_important = 1
            Cs1 = nx.node_connected_component(nx.subgraph(g, set(nx.nodes(g)) - sep1), g.graph['st'][0])
            for sep2 in sep:
                if sep2 == sep1:
                    continue
                if len(sep2) <= len(sep1):
                    Cs2 = nx.node_connected_component(nx.subgraph(g, set(nx.nodes(g)) - sep2), g.graph['st'][0])
                    if Cs2.issubset(Cs1): # S1 is not important because found S2 closer to s which is not bigger
                        is_important = 0

            if is_important:
                important_list.append(sep1)
    return important_list


if __name__ == '__main__':
    print('Listing all important minimal seperators smaller than some k')
edge_prob = 0.2
weighted = 0
num_nodes = 6
num_edges = -1 # this will be used only in full_coverage mode set to -1 if all possible combinations are required
full_coverage = 1 # fully checked up to 6 nodes -1 edges
use_random_edges = 1 # in full coverage mode: set to 1 to cause each iteration to have num_edges edges drawn randomly
max_iterations = 10000 # limit the maximum test iterations
visualize = 0
start = time.time()

repeat_last_problem = 0
use_random_graph = 1 # set to 0 to force a user specific graph construction defined in the code below

if repeat_last_problem:
    print(f"Using last graph from previous run")
elif full_coverage:
    print(f"Running through all applicable graphs with {num_nodes} nodes")
else:
    print(f"Using a random graph")

print(f"Edge probability: {edge_prob}")
print(f"Number of nodes: {num_nodes}")
if weighted:
    print(f"Graph is weighted- minimum weight will be calculated")
else:
    print(f"Graph is unweighted- minimum cardinality will be calculated")

if edge_prob >= 1 or edge_prob <= 0:
    print("Error: edge probability should be inside (0,1)")

# create the graph
if repeat_last_problem:
    num_possible_edges = 1
    edges = None
    g = nx.read_gml("last_g.gml", destringizer=int) # use from previous run
elif full_coverage:
    # generate all applicable graphs and s-t combinations
    g = nx.Graph()
    g.add_nodes_from(range(num_nodes))
    if weighted == 1:
        g = add_weights(g, method = 'random')
        g.graph['weighted'] = 1
    else:
        g.graph['weighted'] = 0
    edges = list(combinations(range(num_nodes), 2))  # all pairs in N
    num_possible_edges = len(edges)
else:
    num_possible_edges = 1
    edges = [None]
    if use_random_graph:
        g= randomize_graph(num_nodes, edge_prob)
        # add weights to the graph
        if weighted == 1:
            g = add_weights(g, method = 'random')
            g.graph['weighted'] = 1
        else:
            g.graph['weighted'] = 0
        [s, t] = randomize_st(g)
    else: # contstruct a specific graph of interest here
        g = nx.Graph()
        g.add_nodes_from(range(num_nodes))
        edges = [(0,1),(1,2),(2,3),(3,4),(1,5),(5,6),(6,4),]
        g.add_edges_from(edges)
        [s, t] = [0,4]
        if weighted == 1:
            g = add_weights(g, method = 'random')
            g.graph['weighted'] = 1
        else:
            g.graph['weighted'] = 0

    # define terminals

    g.graph['st'] = (s,t)
    nx.write_gml(g, "last_g.gml") # save for next time


total_count = 0
if num_edges < 0:
    num_edges_iter = range(num_possible_edges) # use graphs with all possible combinations of edges
else:
    num_edges_iter = [num_edges] # use only the graphs with the required number of edges

for k in range(len(num_edges_iter)):
    if total_count == max_iterations:
        break
    if use_random_edges and not repeat_last_problem:
        num_edges = random.sample(num_edges_iter,1)[0]
    else:
        num_edges = num_edges_iter[k]
    if edges == None:
        edges_comb_iter = [0] # not needed
        num_combinations = 1
    else:
        edges_comb_iter = combinations(edges, num_edges)
        num_combinations = math.comb(len(edges), num_edges)

    for n in range(num_combinations):
        if total_count == max_iterations:
            break
        if use_random_edges and not repeat_last_problem:
            edges_choice = random.sample(edges, num_edges)
        elif not repeat_last_problem:
            edges_choice = edges_comb_iter.__next__()

        if full_coverage and not repeat_last_problem:
            g.clear_edges()
            g.add_edges_from(edges_choice)
            st_list = gen_all_possible_st(g)
        else:
            st_list = [0] # not needed
        for st in st_list:
            total_count += 1
            if total_count == max_iterations:
                break
            if full_coverage and not repeat_last_problem:
                g.graph['st'] = st
            # visualize
            if visualize:
                visualize_g(g)
                print(f"Seperating s = {g.graph['st'][0]} from t = {g.graph['st'][1]}")
            # use the algorithm to enumerate separators
            K = 10
            enum_algorithms.gen_cuts_recursive_result = []
            seperators1 = enum_algorithms.gen_important_small_seps(g, g.graph['st'][0], g.graph['st'][1], K)
            seperators2 = enum_algorithms. enumeration_exhaustive(g, g.graph['st'][0], g.graph['st'][1])

            important2 = find_important_minimal(seperators2, g, K)
                # Check that both methods give the same result:
            nomatch = 0
            if len(seperators1) != len(important2):
                nomatch = 1
            else:
                for sep in seperators1:
                    if not sep in important2:
                        nomatch = 1
            if nomatch:
                print(f"Seperators don't match at count {total_count}:")
                print(f'seperators1: {seperators1}')
                print(f'seperators2: {seperators2}')
                print(f'important2: {important2}')
                bail(g)

            # Checking if the separators are not minimal, or not important if the algorithms are correct this should never happen
            s = find_non_minimal_st_sep(g, seperators1)
            if s[0] != []:
                print(f"in seperators1: bad separator {s[0]}")
                bail(g)
            s = find_non_minimal_st_sep(g, seperators2)
            if s[0] != []:
                print(f"in seperators2: bad separator {s[0]}")
                bail(g)

end = time.time()
print(f'Run time: {end - start} seconds')
if total_count == max_iterations:
    print(f"Maximum number of iterations of {max_iterations} reached")
print(f"compare ok")

exit(0)
import networkx as nx
import enum_algorithms
import matplotlib.pyplot as plt
from utils import randomize_graph, add_weights, randomize_st, gen_all_possible_st
from itertools import combinations
import time

def show_debug_stack(debug_stack, pos):
    for res in debug_stack:
        node_color = ['white'] * g.number_of_nodes()
        node_color[res[2].graph['st'][0]] = 'magenta' # graph s
        node_color[res[2].graph['st'][1]] = 'pink'    # graph t
        for k in res[0]:
            node_color[k] = 'green'  # Set A
        for k in res[1]:
            node_color[k] = 'blue'  # Set B
        for k in res[3]:
            node_color[k] = 'grey'  # Separator
        nx.draw_networkx(res[2], pos = pos, node_color=node_color)
        plt.show()

if __name__ == '__main__':
    print('Minimal seperator enumeration')
edge_prob = 0.2
weighted = 0
num_nodes = 7
full_coverage = 0 # fully checked up to 6 nodes
visualize = 1
start = time.time()

repeat_last_problem = 0
use_random_graph = 0 # set to 0 to force a user specific graph construction defined in the code below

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
    edges = [None]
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
else: # contstruct a specific graph of interest here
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
    else:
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
for k in range(num_possible_edges):
    for edges_choice in combinations(edges, k):
        if full_coverage and not repeat_last_problem:
            g.clear_edges()
            g.add_edges_from(edges_choice)
            st_list = gen_all_possible_st(g)
        else:
            st_list = [None]
        for st in st_list:
            total_count += 1
            if full_coverage and not repeat_last_problem:
                g.graph['st'] = st
            #print(f'{k}    {edges_choice}     {st_list}      {total_count}')
            # visualize
            if visualize:
                node_color = ['white'] * g.number_of_nodes()
                node_color[g.graph['st'][0]] = 'magenta'
                node_color[g.graph['st'][1]] = 'pink'
                pos = nx.spring_layout(g, seed=2)
                nx.draw_networkx(g, pos = pos, node_color=node_color)
                plt.show()
                print(f"Seperating s = {g.graph['st'][0]} from t = {g.graph['st'][1]}")
            # use the algorithm to enumerate separators
            seperators1, debug_stack = enum_algorithms.RankedMinimalSeps(g, g.graph['st'][0], g.graph['st'][1])
            seperators2 = enum_algorithms. enumeration_exhaustive(g, g.graph['st'][0], g.graph['st'][1])

            if repeat_last_problem or not full_coverage:
                print(f"Enumerating separators")
                print(seperators1)
                print(f"compare to exhaustive algorithm")
                print(seperators2)

            # Compare the two results
            if set(seperators1) != set(seperators2):
                print(f"compare Failed at {total_count}")
                if full_coverage:
                    print(f"saving failed graph")
                    nx.write_gml(g, "last_g.gml")  # save for next time
                show_debug_stack(debug_stack, pos)
                exit(-1)

            for sep in seperators1:
                h1 = g.copy()
                h1.remove_nodes_from(sep)
                if nx.has_path(h1, g.graph['st'][0], g.graph['st'][1]):
                    print(f"bad separator {sep}")
                    exit(-1)

            for sep in seperators2:
                h1 = g.copy()
                h1.remove_nodes_from(sep)
                if nx.has_path(h1, g.graph['st'][0], g.graph['st'][1]):
                    print(f"bad separator {sep}")
                    exit(-1)
end = time.time()
print(f'Run time: {end - start} seconds')
print(f"compare ok")

exit(0)
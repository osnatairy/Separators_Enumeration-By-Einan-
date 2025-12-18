import networkx as nx
from networkx.algorithms.connectivity import minimum_st_node_cut
import heapq
from utils import (randomize_graph, add_weights, randomize_st,
                   gen_all_possible_st,find_non_minimal_st_sep, bail, timeout_manager, import_graph_from_gr)

import numpy as np
import time
from graph_alg_c_lib import fordfulkerson_clib
import array
import ford_fulkerson_bfs
import matplotlib.pyplot as plt
import matplotlib.markers as markers

global do_plots

def visualize_g(g, name, v_designated1 = None, v_designated2 = None, v_designated3 = None, force_plot = 0):
    global do_plots
    if force_plot == 0 and do_plots == 0:
        return
    node_color = ['white'] * g.number_of_nodes()
    node_color[list(g.nodes()).index(g.graph['st'][0])] = 'magenta'
    node_color[list(g.nodes()).index(g.graph['st'][1])] = 'green'
    if v_designated1 != None:
        for v in v_designated1['NODES']:
            node_color[list(g.nodes()).index(v)] = v_designated1['COLOR']

    if v_designated2 != None:
        for v in v_designated2['NODES']:
            node_color[list(g.nodes()).index(v)] = v_designated2['COLOR']

    if v_designated3 != None:
        for v in v_designated3['NODES']:
            node_color[list(g.nodes()).index(v)] = v_designated3['COLOR']

    pos = nx.spring_layout(g, seed=3)
    nx.draw_networkx(g, pos=pos, node_color=node_color, node_shape=markers.MarkerStyle(marker='o',fillstyle='full'))

    pos = nx.spring_layout(g, seed=3)
    nx.draw_networkx(g, pos=pos, node_color=node_color, node_shape=markers.MarkerStyle(marker='o',fillstyle='full'))

    if v_designated2 != None and v_designated3 != None:
        intersect = set(v_designated2['NODES']).intersection(set(v_designated3['NODES']))
        if intersect != set():
            nx.draw_networkx_nodes(g, pos=pos, nodelist=list(intersect), node_color=v_designated2['COLOR'],
                               node_shape=markers.MarkerStyle(marker='o',fillstyle='top'))
    if v_designated1 != None and v_designated3 != None:
        intersect = set(v_designated1['NODES']).intersection(set(v_designated3['NODES']))
        if intersect != set():
            nx.draw_networkx_nodes(g, pos=pos, nodelist=list(intersect), node_color=v_designated1['COLOR'],
                               node_shape=markers.MarkerStyle(marker='o',fillstyle='top'))

    if v_designated1 != None and v_designated2 != None:
        intersect = set(v_designated1['NODES']).intersection(set(v_designated2['NODES']))
        if intersect != set():
            nx.draw_networkx_nodes(g, pos=pos, nodelist=list(intersect), node_color=v_designated1['COLOR'],
                               node_shape=markers.MarkerStyle(marker='o',fillstyle='top'))
    plt.title(name)
    plt.show()

def MinimalstSepCloseToA(G, A):
    s = G.graph['st'][0]
    t = G.graph['st'][1]
    if s not in A: # A must contain s for this case
        return set()
    Na = set()
    for x in A:
        Na |= set(nx.neighbors(G, x))  # set union
    Na = Na - A
    S1 = set(nx.nodes(G))-Na
    Ct = nx.node_connected_component(nx.subgraph(G, S1), t)
    Nc = set()
    for x in Ct:
        Nc |= set(nx.neighbors(G, x))  # set union
    Nc = Nc - Ct
    return Nc

# ListMinSepRecursive: Given a graph G, nodes s and t and sets A and U, find all s-t separators S such that
# A is a subset of Cs(S) (the connected component of G-S that includes s) and there is no node in Cs(S) whcih is also in U
# (the intersection of U and Cs(S) is empty).
# As a result of this definition, when calling ListMinSepRecurs(A, U) with A = {s} and U = Neighbors(t), the result will be
# all s-t separators of G. The algorithm is from Ken Takata- "Spaec-optimal, backtracking algorithms to list the minimal vertex seoarators of a graph"
timeline2 = []

ListMinSepRecursive_result = []
def ListMinSepRecursive(G, A, U, name):
    global timeline2
    global start_time2
    visualize_g(G,name, {'NODES': A, 'COLOR': 'blue'}, {'NODES': U, 'COLOR': 'red'})
    SA = MinimalstSepCloseToA(G, A)
    #visualize_g(G, {'NODES': A, 'COLOR': 'blue'}, {'NODES': U, 'COLOR': 'red'}, {'NODES': SA, 'COLOR': 'grey'})
    A_star = set(nx.node_connected_component(nx.subgraph(G,set(nx.nodes(G))-SA), G.graph['st'][0]))
    visualize_g(G,"", {'NODES': A_star, 'COLOR': 'blue'}, {'NODES': U, 'COLOR': 'red'}, {'NODES': SA, 'COLOR': 'grey'})
    if A_star.intersection(U) == set():
        A = A_star.copy()
        NAlessU = set()
        for x in A:
            NAlessU |= set(nx.neighbors(G, x)) - U
        NAlessU = NAlessU - A
        visualize_g(G,"", {'NODES': NAlessU, 'COLOR': 'yellow'}, {'NODES': U, 'COLOR': 'red'}, {'NODES': SA, 'COLOR': 'grey'})
        if len(NAlessU) > 0:
            v = NAlessU.pop()
            ListMinSepRecursive(G, A|{v}, U, name + '+A')
            ListMinSepRecursive(G, A, U|{v}, name + '+U')
        else:
            t = time.time()-start_time2
            timeline2.append(t)
            visualize_g(G,"", {'NODES': A_star, 'COLOR': 'blue'}, {'NODES': U, 'COLOR': 'red'},
                        {'NODES': SA, 'COLOR': 'black'})
            ListMinSepRecursive_result.append(SA) # output to list


def ListMinSepTakata(G):
    global ListMinSepRecursive_result
    global start_time2
    start_time2 = time.time()
    s = G.graph['st'][0]
    t = G.graph['st'][1]
    Nt = set(nx.neighbors(G, t))
    ListMinSepRecursive_result = []
    ListMinSepRecursive(G, {s}, Nt, 'Root')
    total_time = time.time() - start_time2
    print(f"Return 2 after {total_time} sec")
    return ListMinSepRecursive_result, timeline2, total_time


if __name__ == '__main__':
    global do_plots

    do_plots = 1  # set to 0 to disable plots

    print("Start algorithm visualization")
    configuration = {
        'RAND_ST': [], # set to a tuple of two integers to force the st pair, or leave empty for random
        'EDGE_PROB': 0.08,
        'NUM_NODES': 100,
        'K': 44, #36
        'VISUALIZE': 1,
        'LIMIT_RUNTIME': 3600,
        'DO_CHECK_FOR_BAD_SEPS': 0, # set to 1 to check for bad separators at the end of the run. This should be 0 if you trust the algorithms
        'RESULT_FILENAME': 'result.json',
        'REPEAT_LAST_PROBLEM': 0
    }


    rand_st = configuration['RAND_ST']  # set to a tuple of two integers to force the st pair, or leave empty for random
    edge_prob = configuration['EDGE_PROB']
    num_nodes = configuration['NUM_NODES']
    K = configuration['K']
    visualize = configuration['VISUALIZE']
    limit_runtime = configuration['LIMIT_RUNTIME']
    do_check_for_bad_seps = configuration['DO_CHECK_FOR_BAD_SEPS']
    result_filename = configuration['RESULT_FILENAME']
    repeat_last_problem = configuration['REPEAT_LAST_PROBLEM']



    use_random_graph = 0
    if repeat_last_problem:
        print(f"Using last graph from previous run")
        use_random_graph = 1
    if edge_prob >= 1 or edge_prob <= 0:
        print("Error: edge probability should be inside (0,1)")

    # create the graph

    if repeat_last_problem:
        num_possible_edges = 1
        edges = None
        g = nx.read_gml("last_g.gml", destringizer=int) # use from previous run
    else:
        num_possible_edges = 1
        edges = [None]
        if use_random_graph:
            print(f"Edge probability: {edge_prob}")
            g= randomize_graph(num_nodes, edge_prob)
            g.graph['weighted'] = 0
            if rand_st == []:
                [s, t] = randomize_st(g)
            else:
                [s, t] = rand_st

        else: # contstruct a specific graph of interest here
            #g = nx.chvatal_graph()
            #g = nx.grid_2d_graph(3, 4)
            g = nx.triangular_lattice_graph(2, 4)

            mapping = {old_label: new_label for new_label, old_label in enumerate(g.nodes())}
            g = nx.relabel_nodes(g, mapping)
            g.graph['weighted'] = 0
            [s,t] = [0, 5]



        print(f"Number of nodes: {len(g.nodes())}")
        # define terminals

        g.graph['st'] = (s,t)
        nx.write_gml(g, "last_g.gml") # save for next time
        print(f"Saved graph to last_g.gml")

    if visualize:
        visualize_g(g, "Input Graph", force_plot=1)
        print(f"Seperating s = {g.graph['st'][0]} from t = {g.graph['st'][1]}")

    seperators2, t2, total_time2 = ListMinSepTakata(g)
    print(ListMinSepRecursive_result)
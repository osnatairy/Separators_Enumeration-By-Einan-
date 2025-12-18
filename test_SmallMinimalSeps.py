import networkx as nx
import enum_algorithms
import random
import datetime
from utils import (visualize_g, randomize_graph, add_weights, randomize_st, reset_random_seed,
                   gen_all_possible_st,find_non_minimal_st_sep, bail, timeout_manager, import_graph_from_gr)
from itertools import combinations
import time
import math
import multiprocessing
import json
import platform

# Find all minimal separators for which no other minimal separator is closer to s and has cardinality smaller or equal
# to k

machine_name = platform.node()
if machine_name == 'DESKTOP-P4DB9IQ':
    pace_files_path = "C:\\Users\\Einan\\Dropbox\\PC\\Documents\\Study\\Thesis\\Projects\\data\\Treewidth-PACE-2017-instances-master\\gr\\exact\\"
elif machine_name == "LAPTOP-2FG4Q9HA":
    pace_files_path = ".\\data\\Treewidth-PACE-2017-instances-master\\gr\\exact\\"
else:
    # url = "https://github.com/freetdi/named-graphs/blob/master/gr/"
    pace_files_path = "../../Treewidth-PACE-2017-instances-master/gr/exact/"

if __name__ == '__main__':
    print('Listing all important minimal seperators smaller than some k')
    print("Run started at:", datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    print(f"Machine name: {machine_name}")
    # configure parameters
    # configuration = {
    #     'RUN_NUMBER': 0,
    #     'USE_PACE_FILE': 2, # set to 0 for no pace file, or to an integer to use that number for the pace file
    #     'RAND_ST': [], # set to a tuple of two integers to force the st pair, or leave empty for random
    #     'EDGE_PROB': 0.08,
    #     'WEIGHTED': 0,
    #     'NUM_NODES': 100,
    #     'K': 44, #36
    #     'NUM_EDGES': -1, # this will be used only in full_coverage mode. set to -1 if all possible combinations are required
    #     'FULL_COVERAGE': 0, # go over all combinations of edges (fully checked up to 6 nodes -1 edges)
    #     'USE_RANDOM_EDGES': 1, # in full coverage mode: set to 1 to cause each iteration to have num_edges edges drawn randomly
    #     'MAX_ITERATIONS': 100, # limit the maximum test iterations
    #     'VISUALIZE': 0,
    #     'LIMIT_RUNTIME': 3600, # in seconds
    #     'SKIP1': 0, #set to 1 to skip the first algorithm (parametrized)
    #     'SKIP2': 0, #set to 1 to skip the second algorithm (Takata)
    #     'SKIP3': 0,  # set to 1 to skip the third algorithm (Ranked Enumeration of Separators)
    #     "MINIMAL_ONLY": 1, # set to 1 to find only minimal separators in the Ranked Enumeration algorithm, or 0 to find all separators
    #     'DO_CHECK_FOR_BAD_SEPS': 0, # set to 1 to check for bad separators at the end of the run. This should be 0 if you trust the algorithms
    #     'RESULT_FILENAME': 'result.json'
    # }

    with open('config_test_SmallMinimalSeps.json', 'r') as f:
        configuration = json.load(f)
    run_number = configuration['RUN_NUMBER'] # This is an arbitrary number to set the random seed, so that the results are reproducible
    use_pace_file = configuration['USE_PACE_FILE'] # set to 0 for no pace file, or to an integer to use that number for the pace file
    rand_st = configuration['RAND_ST'] # set to a tuple of two integers to force the st pair, or leave empty for random
    edge_prob = configuration['EDGE_PROB'] # edge probability for the random graph, should be in (0,1]
    weighted = configuration['WEIGHTED'] # set to 0 for a unweighted graph (weighted not supported yet)
    num_nodes = configuration['NUM_NODES'] # number of nodes in the graph (for random graph only), should be at least 2
    K = configuration['K'] # the maximum cardinality of the minimal separators to find, only use by the SmallMinimalSeps algorithm
    num_edges = configuration['NUM_EDGES'] # this will be used only in full_coverage mode. set to -1 if all possible combinations are required
    full_coverage = configuration['FULL_COVERAGE'] # go over all combinations of edges (fully checked up to 6 nodes -1 edges)
    use_random_edges = configuration['USE_RANDOM_EDGES'] # in full coverage mode: set to 1 to cause each iteration to have num_edges edges drawn randomly
    max_iterations = configuration['MAX_ITERATIONS'] # limit the maximum test iterations when iterating over random combinations of edges
    visualize = configuration['VISUALIZE'] # set to 1 to visualize the graph and the separators found (usefull for small graphs)
    limit_runtime = configuration['LIMIT_RUNTIME'] # in seconds, this is the maximum time to run each algorithm
    skip1 = configuration['SKIP1'] #set to 1 to skip the SmallMinimalSeps algorithm
    skip2 = configuration['SKIP2'] #set to 1 to skip the Takata algorithm
    skip3 = configuration['SKIP3'] #set to 1 to skip the RankedEnumSeps algorithm
    minimal_only = configuration['MINIMAL_ONLY'] # set to 1 to find only minimal separators in the Ranked Enumeration algorithm, or 0 to find all separators
    do_check_for_bad_seps = configuration['DO_CHECK_FOR_BAD_SEPS'] # set to 1 to check for bad separators at the end of the run. This should be 0 if you trust the correctness of the algorithms
    result_filename = configuration['RESULT_FILENAME'] # the file to save the results to, should be a valid path
    # print configuration for reference
    for key in configuration:
        print(repr(key), ":", configuration[key])

    reset_random_seed(run_number)
    start = time.time()

    repeat_last_problem = 0 # for debug: set to 1 to repeat the last problem
    use_random_graph = 1 # set to 0 to force a user specific graph construction defined in the code below

    if repeat_last_problem:
        print(f"Using last graph from previous run")
    elif use_pace_file: # set to 0 for no pace file, or to an integer to use that number for the pace file
        full_coverage = 0
        use_random_edges = 0
        use_random_graph = 0
        filename = 'ex' + f"{use_pace_file:03d}" + '.gr.xz'
        g = import_graph_from_gr(pace_files_path + filename)
        num_nodes = len(g.nodes())
    elif full_coverage:
        print(f"Running through all applicable graphs with {num_nodes} nodes")
    else:
        print(f"Using a random graph")

    if weighted:
        print(f"Weighted graph is not supported yet")
        exit(-1)
    else:
        print(f"Graph is unweighted- minimum cardinality will be calculated")

    if edge_prob > 1 or edge_prob <= 0:
        print("Error: edge probability should be inside (0,1]")
        exit(-1)
    # create the graph

    if repeat_last_problem: # use the last graph from the previous run
        num_possible_edges = 1
        edges = None
        g = nx.read_gml("last_g.gml", destringizer=int) # use from previous run
    elif full_coverage: # generate all possible graphs with num_nodes nodes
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
    else: # use a random graph or a specific graph
        num_possible_edges = 1
        edges = [None]
        if use_random_graph:
            print(f"Edge probability: {edge_prob}")
            g= randomize_graph(num_nodes, edge_prob, seed=run_number) # run_number
            # add weights to the graph
            if weighted == 1:
                g = add_weights(g, method = 'random')
                g.graph['weighted'] = 1
            else:
                g.graph['weighted'] = 0
            if rand_st == []:
                [s, t] = randomize_st(g)
            else:
                [s, t] = rand_st

        else: # Use PACE file or manually construct a specific graph
            if not use_pace_file:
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
            else:
                if rand_st == []:
                    [s, t] = randomize_st(g)
                else:
                    [s, t] = rand_st


        print(f"Number of nodes: {len(g.nodes())}")
        # define terminals

        g.graph['st'] = (s,t)
        nx.write_gml(g, "last_g.gml") # save graph to allow to use it in the next run by setting repeat_last_problem = 1


    total_count = 0
    if num_edges < 0:
        num_edges_iter = range(num_possible_edges) # use graphs with all possible combinations of edges
    else:
        num_edges_iter = [num_edges] # use only the graphs with the required number of edges

    for k in range(len(num_edges_iter)): # iterate over the number of edges (one iteration for deterministic graphs)
        if total_count == max_iterations:
            break
        if use_random_edges and not repeat_last_problem:
            num_edges = random.sample(num_edges_iter,1)[0]
        else:
            num_edges = num_edges_iter[k]
        if edges == [None] or edges == None:
            edges_comb_iter = [0] # not needed
            num_combinations = 1
        else:
            edges_comb_iter = combinations(edges, num_edges)
            num_combinations = math.comb(len(edges), num_edges)

        for n in range(num_combinations): # iterate over the combinations of edges (one iteration for deterministic graphs)
            if total_count == max_iterations:
                break
            if use_random_edges and not repeat_last_problem:
                edges_choice = random.sample(edges, num_edges)
            elif not repeat_last_problem and not use_pace_file:
                edges_choice = edges_comb_iter.__next__()

            if full_coverage and not repeat_last_problem:
                g.clear_edges()
                g.add_edges_from(edges_choice)
                st_list = gen_all_possible_st(g)
            else:
                st_list = [0] # not needed
            for st in st_list: # iterate over the s-t pairs (one iteration for deterministic graphs if s-t is given)
                if total_count == max_iterations:
                    break
                total_count += 1
                if full_coverage and not repeat_last_problem:
                    g.graph['st'] = st
                # visualize
                if visualize:
                    visualize_g(g)
                    print(f"Seperating s = {g.graph['st'][0]} from t = {g.graph['st'][1]}")
                # use the algorithm to enumerate separators

                print(f"Run time limited to {limit_runtime} seconds")
                if not skip1:
                    event = multiprocessing.Event()
                    enum_algorithms.start_time = time.time()
                    p = multiprocessing.Process(target=timeout_manager, args=(event, enum_algorithms.start_time, limit_runtime))
                    p.start()
                    seperators1, t1, total_time1 = enum_algorithms.SmallMinimalSeps(g, K, event)
                    if p.is_alive():
                        p.terminate()
                        p.join()
                else:
                    seperators1 = []
                    t1 = []
                    total_time1 = None
                if seperators1 == None:
                    print(f"Problem with the first algorithm at count {total_count}")
                    exit(-1)

                if not skip2:
                    event = multiprocessing.Event()
                    enum_algorithms.start_time = time.time()
                    p = multiprocessing.Process(target=timeout_manager, args=(event, enum_algorithms.start_time, limit_runtime))
                    p.start()
                    seperators2, t2, total_time2 = enum_algorithms.ListMinSepTakata(g, event)
                    if p.is_alive():
                        p.terminate()
                        p.join()
                else:
                    seperators2 = []
                    t2 = []
                    total_time2 = None

                if not skip3:
                    event = multiprocessing.Event()
                    enum_algorithms.start_time = time.time()
                    p = multiprocessing.Process(target=timeout_manager, args=(event, enum_algorithms.start_time, limit_runtime))
                    p.start()
                    seperators3, t3, total_time3 = enum_algorithms.RankedEnumSeps(g, event, minimal_only=minimal_only)
                    print("found minimal separators: ", seperators2)
                    print("found separators: ", seperators3)
                    if p.is_alive():
                        p.terminate()
                        p.join()
                else:
                    seperators3 = []
                    t3 = []
                    total_time3 = None

                sep1 = set([frozenset(x) for x in seperators1])
                sep2 = set([frozenset(x) for x in seperators2])
                sep3 = set([frozenset(x) for x in seperators3])

                in_sep2_not_in_sep1 = sep2 - sep1
                in_sep1_not_in_sep2 = sep1 - sep2
                in_sep2_not_in_sep3 = sep2 - sep3
                in_sep3_not_in_sep2 = sep3 - sep2

                non_min_3 = find_non_minimal_st_sep(g, seperators3)
                seperators1_len = []
                seperators2_len = []
                seperators3_len = []
                seperators3_ismin = []
                #print("seperators1")
                for s in seperators1:
                    seperators1_len.append(len(s))

                for s in seperators2:
                    seperators2_len.append(len(s))


                k = 0
                for s in seperators3:
                    seperators3_len.append(len(s))
                    if k in non_min_3[2]: # check if the separator is index is in the non-minimal separators list
                        seperators3_ismin.append(0)
                    else:
                        seperators3_ismin.append(1)
                    k += 1
                    # print(s)

                with open(result_filename, 'w') as f1:
                    json.dump([list(map(list, seperators1)), list(map(list, seperators2)), list(map(list, seperators3)),
                            seperators1_len, seperators2_len, seperators3_len, seperators3_ismin , t1, t2, t3,
                            K, g.graph['st'], total_time1, total_time2, total_time3], f1, indent=2)
                nomatch = None
                if skip1 == 0 and skip2 == 0:
                    nomatch = 0
                    if in_sep2_not_in_sep1 or in_sep1_not_in_sep2:
                        print(f'Not in seperators1: {in_sep2_not_in_sep1}')
                        print(f'Not in seperators2: {in_sep1_not_in_sep2}')
                        nomatch = 1
                    if nomatch:
                        print(f"Seperators don't match at count {total_count}:")

                if skip2 == 0 and skip3 == 0:
                    nomatch = 0
                    if in_sep2_not_in_sep3 or in_sep3_not_in_sep2:
                        print(f'Not in seperators3: {in_sep2_not_in_sep3}')
                        print(f'Not in seperators2: {in_sep3_not_in_sep2}')
                        nomatch = 1
                        non_min = find_non_minimal_st_sep(g, list(in_sep3_not_in_sep2))
                        if len(non_min[0]) == len(in_sep3_not_in_sep2): # all additional separators are not minimal
                            print(f'RankedEnumSeps found {len(non_min[0])} non_minimal separators')
                            nomatch = 0 # This is expected, since the third algorithm does not guarantee minimality
                    if nomatch:
                        print(f"Seperators don't match at count {total_count}:")

                bad_seps = None

                if do_check_for_bad_seps:
                    # Checking if the sets are not separators or not minimal, if the algorithms are correct this should never happen
                    bad_seps = 0
                    s = find_non_minimal_st_sep(g, seperators1, check_not_sep = 1)
                    if len(s[0]) > 0 or len(s[1]) > 0:
                        print(f"in seperators1: non separators {s[1]}")
                        print(f"in seperators1: non minimal separators {s[0]}")
                        bad_seps = 1
                    s = find_non_minimal_st_sep(g, seperators2, check_not_sep = 1)
                    if len(s[0]) > 0 or len(s[1]) > 0:
                        print(f"in seperators2: non separators {s[1]}")
                        print(f"in seperators2: non minimal separators {s[0]}")
                        bad_seps = 1
                    s = find_non_minimal_st_sep(g, seperators3, check_not_sep=1)
                    if len(s[1]) > 0:
                        print(f"in seperators3: non separators {s[1]}")
                        bad_seps = 1
                    if bad_seps:
                        print(f"Bad separators found at count {total_count}")
                    else:
                        print(f"No bad seperators")


    end = time.time()
    print(f'Run time: {end - start} seconds')
    if total_count == max_iterations:
        print(f"Maximum number of iterations of {max_iterations} reached")

    if bad_seps or nomatch:
        print(f"compare failed")
    else:
        print(f"compare ok")

    exit(0)
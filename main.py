import networkx as nx
import enum_algorithms
import matplotlib.pyplot as plt
from utils import randomize_graph
from utils import add_weights
from utils import randomize_st


if __name__ == '__main__':
    print('Ranked enumeration of separators')

edge_prob = 0.2
weighted = 0
num_nodes = 14

repeat_last_problem = 1

if repeat_last_problem:
    print(f"Using graph from previous run")
else:
    print(f"Using random graph")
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
    g = nx.read_gml("last_g.gml", destringizer=int) # use from previous run
else:
    g= randomize_graph(num_nodes, edge_prob)
    # add weights to the graph
    if weighted == 1:
        g = add_weights(g, method = 'random')
        g.graph['weighted'] = 1
    else:
        g.graph['weighted'] = 0
    # define terminals
    [s,t] = randomize_st(g)
    g.graph['st'] = (s,t)
    nx.write_gml(g, "last_g.gml") # save for next time


# visualize
node_color = ['white'] * g.number_of_nodes()
node_color[g.graph['st'][0]] = 'magenta'
node_color[g.graph['st'][1]] = 'pink'
nx.draw_networkx(g, node_color = node_color)
plt.show()

print(f"Separating s = {g.graph['st'][0]} from t = {g.graph['st'][1]}")

# use the algorithm to enumerate separators
separators1 = enum_algorithms.RankedEnumSeps(g, g.graph['st'][0], g.graph['st'][1])
print(f"Enumerating separators")
print(separators1)

separators2 = enum_algorithms. enumeration_exhaustive(g, g.graph['st'][0], g.graph['st'][1])
print(f"compare to exhaustive algorithm")
print(separators2)

for sep in separators1:
    h1 = g.copy()
    h1.remove_nodes_from(sep)
    if nx.has_path(h1, g.graph['st'][0], g.graph['st'][1]):
        print(f"bad separator {sep}")

for sep in separators2:
    h1 = g.copy()
    h1.remove_nodes_from(sep)
    if nx.has_path(h1, g.graph['st'][0], g.graph['st'][1]):
        print(f"bad separator {sep}")

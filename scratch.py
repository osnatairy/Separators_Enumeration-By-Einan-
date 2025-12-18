import enum_algorithms
import networkx as nx
import numpy as np

G = nx.read_gml("debug_1.gml", destringizer=int) # use from previous run
s = 72
t = 112
K = 19

S = enum_algorithms.min_st_v_cut(G, s, t, K)
print(S)
# Separators_Enumeration
Algorithms for enumerating graph separators.

This project is about implementing efficient algorithms for graph separators enumeration.
The important files are:
enum_algorithms.py: Contains various algorithms used for the enumeration tasks.
utils.py: Contains utility functions
test_... : various test scripts for testing some of the algorithms in enum_algorithms.py

Main algorithms:

Finding all important separators which size does not exceed k
------------------------------------------------------------
The function gen_important_small_seps() enumerates all important st-separators which size does not exceed k. 
Uses the function gen_cuts_recursive which is based on an adaptation of the recursive pseudocode 
from Michal Wlodarczyk Lecture notes. 

The file test_gen_small_important_seps.py is the script that tests gen_important_small_seps().
The test can run in several different configurations such as:
* Run all possible graphs with N nodes
* Run one graph randomized according a specific number of nodes and edges.
* Run with the previous graph (useful for debugging when there is a failure)

There is an option to limit the number of graphs (useful when the number of possible graphs is too big)
In all runs the test calculates the result using the algorithm (efficient) and then runs an exhaustive 
search for the separators (non-efficients). When there is no match between the results, the program stops 
and the graph that caused the failure is saved in a file last_g.gml, so it can be debugged later.

Note that the exhaustive search is usable only for small graphs, as its run time grows to big at some point.


Finding from all separators not larger than k, those that are closest to s (meaning any closer separator must be larger than k)
-----------------------------------------------------------------------------------------------------------------------------
The function ClosestTos() enumerates all minimal st-separators which size does not exceed k, and for which 
there is no other minimal st-separator closer to s which size is k or smaller. 

The file test_ClosestTos.py contains the script that tests ClosestTos().

The different configurations of the test file are similar to the ones described above for the previous test script.


Finding all minimal separators whose size is equal or smaller to k
------------------------------------------------------------------
The function SmallMinimalSeps() finds all minimal separators with size smaller of equal to K.
The file test_SmallMinimalSeps.py contains the scriptthat tests SmallMinimalSeps()
The different configurations of the test file are similar to the ones described above for the previous test script.

Enumerate separators by size, starting from minimal and up (minimality not guaranteed)
-------------------------------------------------------------------------------------
The function RankedEnumSeps enumerates st-separators ranged by cardinality (can be extended to weight).
This function does not guarantee minimality (except for the separators with minimum size).
The file main_min_sep.py is the script that tests ClosestTos().



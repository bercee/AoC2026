"""NetworkX for Advent of Code: build a graph, then ask it questions instead of writing the algorithm yourself.

Good fit: path / reachability / ordering / flow questions on graphs built from the input.
Poor fit: huge grids searched cell by cell (a hand-written deque or heapq loop is faster; see examples/search.py)
and graphs of millions of nodes (NetworkX stores everything in Python dicts).
"""
import networkx as nx

from utils.vectors import DIRS4, Vec2
from examples import run_demos, show


def demo_building_graphs():
    """Graph, DiGraph, nodes appear on demand, edge attributes, degree"""
    g = nx.Graph()  # undirected; DiGraph is directed
    g.add_edge("a", "b")  # missing nodes are created automatically
    g.add_edges_from([("b", "c"), ("c", "d")])
    g.add_node("lonely")
    assert sorted(g.nodes) == ["a", "b", "c", "d", "lonely"]
    assert g.number_of_nodes() == 5 and g.number_of_edges() == 3
    assert g.has_edge("a", "b") and g.has_edge("b", "a")  # undirected: both directions
    assert sorted(g.neighbors("b")) == ["a", "c"] and g.degree("b") == 2

    d = nx.DiGraph([("a", "b"), ("b", "c")])  # the constructor accepts a list of edges
    assert d.has_edge("a", "b") and not d.has_edge("b", "a")
    assert list(d.successors("b")) == ["c"] and list(d.predecessors("b")) == ["a"]
    assert d.in_degree("a") == 0 and d.out_degree("a") == 1

    # Any hashable object is a node, with attributes attached to nodes and edges.
    w = nx.Graph()
    w.add_node(Vec2(0, 0), kind="start")
    w.add_edge(Vec2(0, 0), Vec2(1, 0), weight=3)
    assert w.nodes[Vec2(0, 0)]["kind"] == "start" and w[Vec2(0, 0)][Vec2(1, 0)]["weight"] == 3
    # Typo trap: g["a"]["zzz"] raises KeyError. Test with has_edge / `in` first.
    assert "a" in g and "zzz" not in g


def demo_parsing_edges_from_input():
    """Typical puzzle input: 'a-b' lines turned into a graph"""
    lines = ["kh-tc", "qp-kh", "de-cg", "ka-co", "yn-aq", "qp-ub", "cg-tb", "vc-aq", "tb-ka", "wh-tc"]
    g = nx.Graph(line.split("-") for line in lines)  # each [a, b] list is an edge
    assert g.number_of_edges() == 10
    components = list(nx.connected_components(g))  # a list of sets of nodes
    sizes = sorted(len(c) for c in components)
    show("component sizes", sizes)
    assert sum(sizes) == g.number_of_nodes()
    assert nx.is_connected(g) is False and nx.number_connected_components(g) == len(components)

    # The component containing one node, and reachability queries:
    assert nx.node_connected_component(g, "kh") == {"kh", "tc", "qp", "ub", "wh"}
    assert nx.has_path(g, "kh", "ub") and not nx.has_path(g, "kh", "de")


def demo_shortest_paths():
    """BFS for unweighted graphs, Dijkstra for weighted ones, and what happens with no path"""
    g = nx.Graph()
    g.add_weighted_edges_from([("a", "b", 7), ("a", "c", 9), ("a", "f", 14), ("b", "c", 10), ("b", "d", 15),
                               ("c", "d", 11), ("c", "f", 2), ("d", "e", 6), ("e", "f", 9)])
    # Without weight= every edge counts as 1 (hops). With weight="weight" Dijkstra is used.
    assert nx.shortest_path_length(g, "a", "e") == 2
    assert nx.shortest_path_length(g, "a", "e", weight="weight") == 20
    assert nx.shortest_path(g, "a", "e", weight="weight") == ["a", "c", "f", "e"]
    assert nx.dijkstra_path_length(g, "a", "e") == 20  # "weight" is the default attribute name here

    dist = nx.single_source_dijkstra_path_length(g, "a")  # distances from a to every node, as a dict
    assert dist == {"a": 0, "c": 9, "b": 7, "f": 11, "d": 20, "e": 20}
    all_pairs = dict(nx.all_pairs_shortest_path_length(g))  # hop counts between every pair
    assert all_pairs["a"]["e"] == 2

    # No route raises an exception instead of returning None:
    g.add_node("island")
    try:
        nx.shortest_path(g, "a", "island")
    except nx.NetworkXNoPath:
        show("no path to 'island'", "NetworkXNoPath raised")
    # Also available: astar_path (with a heuristic), bellman_ford_path (negative weights), nx.bfs_tree, nx.dfs_preorder_nodes.


def demo_grid_as_a_graph():
    """Turn a maze into a graph with Vec2 nodes, then ask for the shortest path"""
    maze = [
        "S.#.....",
        ".##.###.",
        "....#...",
        ".####.#.",
        "......#E",
    ]
    open_cells = {Vec2(x, y) for y, row in enumerate(maze) for x, ch in enumerate(row) if ch != "#"}
    g = nx.Graph()
    for cell in open_cells:
        for d in DIRS4:
            if cell + d in open_cells:
                g.add_edge(cell, cell + d)  # the edge is added once from each side, which is harmless

    start = next(Vec2(x, y) for y, row in enumerate(maze) for x, ch in enumerate(row) if ch == "S")
    end = next(Vec2(x, y) for y, row in enumerate(maze) for x, ch in enumerate(row) if ch == "E")
    steps = nx.shortest_path_length(g, start, end)
    assert steps == 15
    path = nx.shortest_path(g, start, end)
    assert len(path) == steps + 1 and path[0] == start and path[-1] == end

    # Shortcut for fully open rectangles: nx.grid_2d_graph(rows, cols) has (row, col) tuple nodes.
    # Removing the wall nodes gives the same result:
    h = nx.grid_2d_graph(len(maze), len(maze[0]))
    h.remove_nodes_from([(r, c) for r, row in enumerate(maze) for c, ch in enumerate(row) if ch == "#"])
    assert nx.shortest_path_length(h, (0, 0), (4, 7)) == steps
    # Removing a node or edge is also how you answer "what if this wall were gone / this cell blocked?".


def demo_directed_graphs_and_ordering():
    """Topological order, cycles, ancestors, and the longest path in a DAG"""
    deps = nx.DiGraph([("shirt", "tie"), ("tie", "jacket"), ("trousers", "shoes"), ("trousers", "belt"),
                       ("belt", "jacket"), ("socks", "shoes")])
    assert nx.is_directed_acyclic_graph(deps)
    order = list(nx.topological_sort(deps))  # a valid order: every edge goes from earlier to later
    assert order.index("shirt") < order.index("tie") < order.index("jacket")
    # Ties are broken arbitrarily. For a deterministic "alphabetical first" order (common in puzzles):
    assert list(nx.lexicographical_topological_sort(deps))[:3] == ["shirt", "socks", "tie"]

    assert nx.ancestors(deps, "jacket") == {"shirt", "tie", "trousers", "belt"}  # everything that must come first
    assert nx.descendants(deps, "trousers") == {"shoes", "belt", "jacket"}
    assert nx.dag_longest_path(deps) in (["shirt", "tie", "jacket"], ["trousers", "belt", "jacket"])
    assert nx.dag_longest_path_length(deps) == 2

    deps.add_edge("jacket", "shirt")  # now shirt -> tie -> jacket -> shirt
    assert not nx.is_directed_acyclic_graph(deps)
    cycle = nx.find_cycle(deps)  # a list of edges forming a cycle
    assert len(cycle) == 3
    try:
        list(nx.topological_sort(deps))
    except nx.NetworkXUnfeasible:
        show("topological_sort on a cycle", "NetworkXUnfeasible raised")
    # strongly_connected_components finds the "loops" in a directed graph.
    assert {"shirt", "tie", "jacket"} in list(nx.strongly_connected_components(deps))


def demo_cliques_and_subgraphs():
    """Maximal cliques ("everyone is connected to everyone") and induced subgraphs"""
    g = nx.Graph([("a", "b"), ("a", "c"), ("b", "c"), ("c", "d"), ("d", "e"), ("c", "e"), ("b", "d")])
    cliques = sorted(sorted(c) for c in nx.find_cliques(g))  # every maximal clique
    assert cliques == [["a", "b", "c"], ["b", "c", "d"], ["c", "d", "e"]]
    biggest = max(nx.find_cliques(g), key=len)  # the "LAN party" puzzle: the largest fully-connected group
    assert len(biggest) == 3
    # k_core repeatedly peels off nodes with fewer than k neighbours: peeling a and e leaves b, c, d too thin for k=3.
    assert nx.k_core(g, 2).number_of_nodes() == 5 and nx.k_core(g, 3).number_of_nodes() == 0

    sub = g.subgraph(["a", "b", "c"])  # a read-only VIEW restricted to those nodes
    assert sub.number_of_edges() == 3
    sub_copy = g.subgraph(["a", "b", "c"]).copy()  # .copy() when you need to modify it
    sub_copy.remove_node("a")
    assert "a" in g  # the original is unchanged
    # Triangles through each node: nx.triangles(g) -> {node: count}; the density: nx.density(g).
    assert nx.triangles(g)["c"] == 3


def demo_spanning_trees_and_flow():
    """Minimum spanning tree, and max-flow / min-cut"""
    g = nx.Graph()
    g.add_weighted_edges_from([("a", "b", 1), ("b", "c", 4), ("a", "c", 3), ("c", "d", 2), ("b", "d", 5)])
    mst = nx.minimum_spanning_tree(g)  # Kruskal by default, uses the "weight" attribute
    assert mst.number_of_edges() == 3
    assert mst.size(weight="weight") == 1 + 3 + 2  # total weight of the tree

    # Edge "capacity" attributes drive flow problems.
    net = nx.DiGraph()
    net.add_edge("s", "a", capacity=3)
    net.add_edge("s", "b", capacity=2)
    net.add_edge("a", "t", capacity=2)
    net.add_edge("b", "t", capacity=3)
    net.add_edge("a", "b", capacity=1)
    value, flows = nx.maximum_flow(net, "s", "t")
    assert value == 5 and flows["s"]["a"] + flows["s"]["b"] == 5

    # "Which wires do I cut to split the graph in two?" The minimum cut:
    wires = nx.Graph([("a", "b"), ("b", "c"), ("c", "a"), ("c", "d"), ("d", "e"), ("e", "f"), ("f", "d")])
    cut_edges = nx.minimum_edge_cut(wires)
    assert len(cut_edges) == 1 and set(next(iter(cut_edges))) == {"c", "d"}  # edge orientation is not guaranteed
    cut_value, (left, right) = nx.stoer_wagner(wires)  # global min cut of an undirected graph; gives both sides
    assert cut_value == 1 and {frozenset(left), frozenset(right)} == {frozenset("abc"), frozenset("def")}
    # In an unweighted graph every edge counts as capacity 1 in stoer_wagner.


def demo_copies_and_pitfalls():
    """Graphs are mutable; views, copies and common surprises"""
    g = nx.Graph([("a", "b"), ("b", "c")])
    h = g  # NOT a copy: just another name
    h.add_edge("c", "d")
    assert g.has_edge("c", "d")
    k = g.copy()
    k.remove_node("a")
    assert "a" in g

    # Do not change a graph while iterating over it: iterate over a list() snapshot instead.
    leaves = [node for node in g.nodes if g.degree(node) == 1]  # the snapshot: a and d
    for node in leaves:
        g.remove_node(node)
    assert sorted(g.nodes) == ["b", "c"]

    # Self-loops, parallel edges: Graph keeps one edge per pair (the last attributes win). Use MultiGraph for more.
    m = nx.Graph()
    m.add_edge("x", "y", weight=1)
    m.add_edge("x", "y", weight=5)
    assert m.number_of_edges() == 1 and m["x"]["y"]["weight"] == 5
    # Nodes added implicitly through an edge can hide a typo: check g.number_of_nodes() against what you expect.
    # Most results are generators or views (g.nodes, nx.connected_components(...)): wrap in list() / sorted() to print them.


def main() -> None:
    run_demos(globals())


if __name__ == "__main__":
    main()

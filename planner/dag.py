import networkx as nx

graph = nx.DiGraph()

def add_task(task_id):
    graph.add_node(task_id)

def get_order():
    try:
        return list(nx.topological_sort(graph))
    except:
        return [] 
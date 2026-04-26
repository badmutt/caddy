def topo_sort(edges):
    nodes = set(); incoming = {}; outgoing = {}
    for before, after in edges:
        nodes.add(before); nodes.add(after)
        outgoing.setdefault(before, set()).add(after)
        incoming.setdefault(after, set()).add(before)
        incoming.setdefault(before, set())
    ready = [n for n in nodes if not incoming.get(n)]
    order = []
    while ready:
        node = ready.pop(); order.append(node)
        for after in outgoing.get(node, set()):
            incoming[after].discard(node)
            if not incoming[after]: ready.append(after)
    return order

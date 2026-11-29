from algorithms.spanning_tree.union_find import UnionFind


def connected_components(node_ids, edges):
    uf = UnionFind(node_ids)
    for edge in edges:
        uf.union(edge.source, edge.target)
    groups = {}
    for node in sorted(node_ids):
        groups.setdefault(uf.find(node), []).append(node)
    return sorted(groups.values())


def certify(graph, active, chosen, total, components):
    """Sertifikat siklus: maksimum jalur forest <= bobot setiap edge aktif lain."""
    uf = UnionFind(graph.node_ids)
    tree = {n: [] for n in graph.node_ids}
    if len(chosen) != len(graph.node_ids) - len(components) or len(set(chosen)) != len(
        chosen
    ):
        raise ValueError("Jumlah edge MST/MSF tidak valid.")
    if (
        not set(chosen) <= active.keys()
        or sum(active[i].weight_cm for i in chosen) != total
    ):
        raise ValueError("ID, keaktifan atau jumlah bobot salah.")
    for i in chosen:
        e = active[i]
        if not uf.union(e.source, e.target):
            raise ValueError("Siklus ditemukan.")
        tree[e.source].append((e.target, e.weight_cm))
        tree[e.target].append((e.source, e.weight_cm))
    if any(len({uf.find(n) for n in group}) != 1 for group in components):
        raise ValueError("Forest tidak merentangkan komponen graf aktif.")
    # Query maksimum pada jalur dengan binary lifting, O((V+E) log V).
    depth, parent, maximum = {}, {}, {}
    for root, *_ in components:
        stack = [(root, root, 0, 0)]
        while stack:
            node, prev, weight, level = stack.pop()
            depth[node], parent[node], maximum[node] = level, prev, weight
            stack.extend((n, node, w, level + 1) for n, w in tree[node] if n != prev)
    parents, maxima = [parent], [maximum]
    for _ in range(1, max(depth.values(), default=0).bit_length()):
        p, m = parents[-1], maxima[-1]
        parents.append({n: p[p[n]] for n in p})
        maxima.append({n: max(m[n], m[p[n]]) for n in p})

    def path_max(a, b):
        if depth[a] < depth[b]:
            a, b = b, a
        top, diff = 0, depth[a] - depth[b]
        for k in range(diff.bit_length()):
            if diff & (1 << k):
                top, a = max(top, maxima[k][a]), parents[k][a]
        if a == b:
            return top
        for p, m in reversed(list(zip(parents, maxima))):
            if p[a] != p[b]:
                top, a, b = max(top, m[a], m[b]), p[a], p[b]
        return max(top, maximum[a], maximum[b])

    for i in active.keys() - set(chosen):
        e = active[i]
        if path_max(e.source, e.target) > e.weight_cm:
            raise ValueError(f"Solusi belum minimal pada siklus {i}.")
    return True

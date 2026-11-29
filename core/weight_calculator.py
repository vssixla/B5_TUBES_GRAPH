"""Rute siku-siku pada denah. Panjang internal dalam cm."""

from decimal import Decimal


def cable_lengths(a, b, calibration):
    corridor = calibration["corridor_y_px"]
    horizontal = abs(a.x - b.x)
    vertical = 0
    if a.floor_number != b.floor_number:
        riser = calibration["riser_x_px"]
        horizontal = abs(a.x - riser) + abs(b.x - riser)
        vertical = Decimal(str(calibration["interfloor_cable_height_m"])) * 100
    pixels = (
        abs(a.y - corridor[a.floor_number])
        + horizontal
        + abs(b.y - corridor[b.floor_number])
    )
    planar = Decimal(str(calibration["m_per_pixel"])) * 100 * pixels
    if any(v != int(v) for v in (planar, vertical)):
        raise ValueError("Panjang model harus dapat dinyatakan dalam sentimeter bulat.")
    return int(planar), int(vertical)


def validate_routes(graph, raw_edges):
    nodes = {n.node_id: n for n in graph.nodes}
    expected = {}
    for floor in {n.floor_number for n in graph.nodes}:
        devices = [n for n in graph.nodes if n.floor_number == floor]
        hubs = sorted(
            (n for n in devices if n.network_role == "corridor communication module"),
            key=lambda n: n.x,
        )
        for left, right in zip(hubs, hubs[1:]):
            expected[frozenset((left.node_id, right.node_id))] = "corridor"
        for n in (n for n in devices if n not in hubs):
            nearest = sorted(hubs, key=lambda h: (abs(h.x - n.x), h.node_id))
            for h, kind in zip(nearest[:2], ("primary_access", "alternative_access")):
                expected[frozenset((n.node_id, h.node_id))] = kind
    for pair in (("N14", "N22"), ("N01", "N23")):
        expected[frozenset(pair)] = "interfloor"
    actual = {frozenset((e.source, e.target)): e.edge_type for e in graph.edges}
    if actual != expected:
        raise ValueError("Endpoint atau jenis sambungan berbeda dari aturan Pilar 2.")
    for e, row in zip(graph.edges, raw_edges):
        flat, height = cable_lengths(
            nodes[e.source], nodes[e.target], graph.metadata["calibration"]
        )
        if (flat, height, flat + height) != (
            row["route_horizontal_cm"],
            row["route_vertical_cm"],
            e.weight_cm,
        ):
            raise ValueError(f"Panjang rute {e.edge_id} berbeda dari formula.")
        if Decimal(str(row["weight_m"])) * 100 != e.weight_cm:
            raise ValueError(f"Konversi meter {e.edge_id} salah.")

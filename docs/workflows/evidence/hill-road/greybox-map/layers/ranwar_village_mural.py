"""Original matte street painting on the mapped Chapel Road art frontage."""

import math


CECILIA_VILLA = 541428940
STREET_EDGE = 4
PAINT_START = 1.85
PAINT_END = 8.05


def build(collection, scene):
    from L2_facades import Bucket, Frame, M

    building = next(building for building in scene["buildings"] if building["way"] == CECILIA_VILLA)
    ring = building["fp"]
    start, end = ring[STREET_EDGE], ring[(STREET_EDGE + 1) % len(ring)]
    length = math.dist(start, end)
    if length < PAINT_END + 0.25:
        raise ValueError("The Chapel Road painting must fit the mapped street-facing wall.")
    along = tuple((b - a) / length for a, b in zip(start, end))
    signed = sum(a[0] * b[1] - a[1] * b[0] for a, b in zip(ring, ring[1:] + ring[:1]))
    winding = 1.0 if signed > 0.0 else -1.0
    outside = (winding * along[1], -winding * along[0])
    material = M("ranwar_village_mural", (1.0, 1.0, 1.0), 0.94,
                 tex="ranwar_village_mural.png", normal="plaster_normal.png", normal_strength=0.26)
    painting = Bucket("V1_Chapel_Road_Painted_Wall", material)
    Frame(start, along, outside).quad(painting, PAINT_START, PAINT_END, 0.34, 4.67, 0.012,
                                      uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    obj = painting.build(collection)
    obj["village_section"] = "architecture"
    return [obj]

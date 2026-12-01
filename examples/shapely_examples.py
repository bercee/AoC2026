"""Shapely for Advent of Code: 2D polygons, containment, intersections and area.

The rule of thumb: use Shapely when a puzzle talks about *shapes* (a polygon, a region, a rectangle that
must fit inside something). Keep ``utils.vectors.Vec2`` for points, offsets and grid steps. Shapely is 2D only.

Things to know before you start:
  - Coordinates are floats internally. Integers up to 2**53 are exact, which is plenty for AoC.
  - A Polygon is the filled region *including* its border. Its border alone is ``poly.boundary``.
  - ``covers`` = no point lies outside (the border is fine). ``contains`` = the same, but it also needs at
    least one point in the *interior*, so a point or line lying only on the border is covered, not contained.
    AoC "boundary counts as inside" -> use ``covers``; it is the safe default.
  - A polygon is a solid, so a rectangle made of tiles ``[x0..x1] x [y0..y1]`` is ``box(x0, y0, x1, y1)``
    when tile coordinates are the *centres* of the tiles (as in 2025 day 9).
"""
from shapely import STRtree
from shapely.geometry import LineString, Point, Polygon, box

from examples import run_demos, show

# The 2025 day 9 example: red tiles in order, joined by straight horizontal / vertical edges.
CORNERS = [(7, 1), (11, 1), (11, 7), (9, 7), (9, 5), (2, 5), (2, 3), (7, 3)]


def demo_building_shapes():
    """Polygon, box, Point, LineString; a Vec2 works too because it is iterable"""
    poly = Polygon(CORNERS)  # the closing edge back to the first corner is added for you
    assert poly.is_valid and poly.geom_type == "Polygon"
    show("bounds (minx, miny, maxx, maxy)", poly.bounds)

    # utils.vectors.Vec2 is iterable, so Polygon([Vec2(..), ...]) also works: it unpacks to (x, y).
    from utils.vectors import Vec2

    assert Polygon([Vec2(*c) for c in CORNERS]).equals(poly)

    r = box(2, 3, 9, 5)  # box(minx, miny, maxx, maxy): the argument order is NOT (x, y, w, h)
    assert r.bounds == (2.0, 3.0, 9.0, 5.0)
    line = LineString([(0, 0), (4, 0)])
    pt = Point(3, 4)
    show("area / length / point", (r.area, line.length, (pt.x, pt.y)))


def demo_area_and_perimeter():
    """area and length of a polygon (float results: compare with == only for exact values)"""
    poly = Polygon(CORNERS)
    show("area", poly.area)  # the continuous area, NOT the tile count
    show("perimeter", poly.length)
    assert poly.area == 30.0

    # Careful, a classic off-by-one: a rectangle of tiles from (2,3) to (9,5) has 8 * 3 = 24 tiles,
    # but box(2, 3, 9, 5).area is 7 * 2 = 14. Tiles are cells, a Shapely box is the span between centres.
    r = box(2, 3, 9, 5)
    assert r.area == 14.0
    x0, y0, x1, y1 = r.bounds
    tiles = int(x1 - x0 + 1) * int(y1 - y0 + 1)
    assert tiles == 24
    show("tiles in the rectangle (inclusive)", tiles)


def demo_contains_vs_covers():
    """covers = nothing outside; contains additionally needs interior overlap. Use covers for day 9"""
    poly = Polygon(CORNERS)

    inside = box(2, 3, 9, 5)  # its border runs along the polygon's border
    assert poly.covers(inside) and poly.contains(inside)  # a shape with an interior: both are True
    show("covers / contains (rectangle on the border)", (poly.covers(inside), poly.contains(inside)))

    strictly = box(3, 4, 8, 4.5)  # floats are fine
    assert poly.contains(strictly) and poly.covers(strictly)

    sticks_out = box(2, 1, 11, 7)  # the bounding box of the whole polygon: leaves the concave notch
    assert not poly.covers(sticks_out) and not poly.contains(sticks_out)

    # The difference shows for things that lie ONLY on the border: points and lines.
    corner = Point(7, 1)
    assert poly.covers(corner) and not poly.contains(corner)  # on the border: covered, not contained
    edge = LineString([(2, 3), (7, 3)])  # runs along a polygon edge
    assert poly.covers(edge) and not poly.contains(edge)
    assert poly.touches(corner)  # touches: shares border points but no interior points
    show("is the corner (7,1) covered / contained?", (poly.covers(corner), poly.contains(corner)))


def demo_day9_part2_in_a_few_lines():
    """the day 9 part 2 solution: largest tile rectangle spanned by two red tiles inside the polygon"""
    from itertools import combinations

    poly = Polygon(CORNERS)
    best = 0
    for (x1, y1), (x2, y2) in combinations(CORNERS, 2):
        x0, xm = sorted((x1, x2))
        y0, ym = sorted((y1, y2))
        area = (xm - x0 + 1) * (ym - y0 + 1)  # tile count, inclusive of both ends
        if area > best and poly.covers(box(x0, y0, xm, ym)):  # cheap test first: skip covers if it cannot win
            best = area
    assert best == 24  # the example answer
    show("largest valid rectangle (tiles)", best)


def demo_intersection_and_relations():
    """intersects / overlaps / touches / within, and intersection() returning a new shape"""
    a = box(0, 0, 4, 4)
    b = box(2, 2, 6, 6)
    c = box(4, 0, 8, 4)  # shares only the edge x == 4 with a

    assert a.intersects(b) and a.overlaps(b)  # overlaps: share area, neither contains the other
    assert a.intersects(c) and a.touches(c) and not a.overlaps(c)  # touching edges is not overlapping
    assert box(1, 1, 2, 2).within(a)  # within is the reverse of contains

    inter = a.intersection(b)  # the shared region, itself a shape
    assert inter.bounds == (2.0, 2.0, 4.0, 4.0) and inter.area == 4.0
    assert a.union(b).area == 16 + 16 - 4  # inclusion-exclusion, for free
    show("a ∩ b bounds / area", (inter.bounds, inter.area))

    # Cutting a line with a polygon: the part of the line that lies inside.
    line = LineString([(-2, 2), (10, 2)])
    assert a.intersection(line).length == 4.0
    assert a.distance(Point(7, 0)) == 3.0  # distance to the nearest point of the shape


def demo_overlapping_rectangles():
    """area of the union of many rectangles: unary_union merges them and handles the overlap"""
    from shapely import union_all

    rects = [box(0, 0, 3, 3), box(2, 2, 5, 5), box(10, 10, 11, 11)]
    merged = union_all(rects)  # a Polygon or a MultiPolygon when parts are disjoint
    assert merged.geom_type == "MultiPolygon" and len(merged.geoms) == 2
    assert merged.area == 9 + 9 - 1 + 1
    show("union area", merged.area)
    show("component areas", sorted(g.area for g in merged.geoms))


def demo_many_shapes_with_strtree():
    """STRtree: ask 'which of these thousands of shapes touch this one?' without testing every pair"""
    rects = [box(i, 0, i + 1, 1) for i in range(0, 100, 2)]  # 50 unit squares with gaps between them
    tree = STRtree(rects)

    query = box(10, 0, 15, 1)
    hits = tree.query(query, predicate="intersects")  # array of indices into the original list
    assert sorted(hits.tolist()) == [5, 6, 7]  # squares at x=10..11, 12..13, 14..15
    show("squares hit by the query box", sorted(hits.tolist()))

    # nearest() gives the index of the closest shape to a point or shape.
    assert tree.nearest(Point(51, 0.5)) in (25, 26)


def demo_pitfalls():
    """invalid polygons, floats, and when NOT to reach for Shapely"""
    # 1. A self-crossing polygon is "invalid": results of operations on it are unreliable.
    bowtie = Polygon([(0, 0), (4, 4), (4, 0), (0, 4)])
    assert not bowtie.is_valid
    show("bowtie is_valid", bowtie.is_valid)

    # 2. Orientation does not matter for covers/contains, but the vertex ORDER must follow the border.
    #    Shuffled corners make a different (often invalid) polygon, not the same shape.
    assert Polygon(CORNERS).is_valid and not Polygon(sorted(CORNERS)).is_valid

    # 3. Shapely is exact for integer-valued coordinates, but derived values (intersection points,
    #    areas with .5) are floats. Round before comparing: int(round(x)), or compare with a tolerance.
    assert box(0, 0, 3, 3).area == 9.0 and isinstance(box(0, 0, 3, 3).area, float)

    # 4. Shapely cannot answer "which grid tiles are inside?" or count tiles for you: it knows nothing
    #    about cells. For flood fills, neighbour counting and ASCII grids use sets / numpy / networkx.


def main() -> None:
    run_demos(globals())


if __name__ == "__main__":
    main()

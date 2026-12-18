"""Day 4 offline tests: check the OSPF part of the plan, before any router starts.

OSPF neighbors only form when both ends of a cable agree, for example on the area number.
These tests catch a disagreement in about 1 second, instead of waiting a minute for
a neighbor that will never come up.
"""
from render import load_plan

PLAN = load_plan()


def describe(area):
    return "no OSPF" if area is None else f"OSPF area {area}"


def test_ospf_areas_are_whole_numbers():
    for name, router in PLAN["routers"].items():
        if "ospf_area" in router:
            area = router["ospf_area"]
            assert isinstance(area, int) and area >= 0, (
                f"{name}: ospf_area must be a whole number like 0 or 1, not {area!r}"
            )


def test_both_ends_of_a_link_use_the_same_ospf_area():
    for end_a, end_b in PLAN["links"]:
        router_a, router_b = end_a.split(":")[0], end_b.split(":")[0]
        area_a = PLAN["routers"][router_a].get("ospf_area")   # None = OSPF is off
        area_b = PLAN["routers"][router_b].get("ospf_area")
        assert area_a == area_b, (
            f"{router_a} has {describe(area_a)} but {router_b} has {describe(area_b)}: "
            "they're cabled together, so they'd never become OSPF neighbors"
        )

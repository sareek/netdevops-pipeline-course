"""Day 2 tests: check the PLAN itself, before any router starts.

These tests need no lab, so they run in about 1 second ("make check").
They catch typos like the 2 AM mistake before the change goes anywhere near a router.
"""
import ipaddress
from pathlib import Path

import yaml

from render import CONFIG_DIR, ROOT, load_plan, render_all, switch_cables

PLAN = load_plan()


def all_interfaces():
    """Yield (router, port, ip_interface) for every port in the plan, loopbacks included."""
    for name, router in PLAN["routers"].items():
        yield name, "lo", ipaddress.ip_interface(router["loopback"])
        for port, intf in router["interfaces"].items():
            yield name, port, ipaddress.ip_interface(intf["ip"])


def test_every_ip_is_valid():
    # ip_interface() raises an error for things like 10.0.12.300/24 or 10.0.12.1/33.
    for name, router in PLAN["routers"].items():
        ipaddress.ip_interface(router["loopback"])
        for port, intf in router["interfaces"].items():
            ipaddress.ip_interface(intf["ip"])


def test_no_ip_is_used_twice():
    seen = {}
    for name, port, ip in all_interfaces():
        assert ip.ip not in seen, f"{ip.ip} is on both {seen[ip.ip]} and {name}:{port}"
        seen[ip.ip] = f"{name}:{port}"


def test_both_ends_of_a_link_are_on_the_same_subnet():
    for end_a, end_b in PLAN["links"]:
        (ra, pa), (rb, pb) = end_a.split(":"), end_b.split(":")
        net_a = ipaddress.ip_interface(PLAN["routers"][ra]["interfaces"][pa]["ip"]).network
        net_b = ipaddress.ip_interface(PLAN["routers"][rb]["interfaces"][pb]["ip"]).network
        assert net_a == net_b, (
            f"{end_a} is in {net_a} but {end_b} is in {net_b}: "
            "they're cabled together, so they must share one subnet"
        )


def test_links_match_the_lab_topology():
    # network.yml and lab/topology.clab.yml must describe the same cables.
    topology = yaml.safe_load((ROOT / "lab" / "topology.clab.yml").read_text())
    lab_links = {frozenset(link["endpoints"]) for link in topology["topology"]["links"]}
    # Since Day 6 the switch cables count too: they're listed under "switches" in the plan.
    plan_links = {frozenset(link) for link in PLAN["links"] + switch_cables(PLAN)}
    assert plan_links == lab_links


def test_configs_on_disk_match_the_plan():
    # If someone edits frr.conf by hand, or forgets "make render", this fails.
    for name, text in render_all(PLAN).items():
        on_disk = (CONFIG_DIR / name / "frr.conf").read_text()
        assert on_disk == text, f"{name}/frr.conf is out of date. Run: make render"

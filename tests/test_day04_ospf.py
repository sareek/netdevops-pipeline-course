"""Day 4 lab tests: is OSPF really working on the running routers?

Three checks, all built from network.yml:
    1. Each router sees the router at the other end of every cable as an OSPF neighbor,
       in state "Full" (= they've swapped their maps of the network).
    2. Each router has learned the other routers' loopbacks from OSPF.
       (Since Day 5 it also learns them from BGP, and uses BGP's copy. See the Day 5 lesson.)
    3. Loopback-to-loopback ping works, e.g. from 1.1.1.1 to 2.2.2.2.
       Before Day 4 this failed: nobody had told r1 where 2.2.2.2 is.
"""
import ipaddress
import time

import pytest

from render import load_plan

PLAN = load_plan()
OSPF_ROUTERS = {name: r for name, r in PLAN["routers"].items() if "ospf_area" in r}

# OSPF needs a few seconds after start-up to find its neighbors and build its map.
# We check every 2 seconds, for up to 60 seconds.
WAIT_ATTEMPTS = 30
WAIT_SECONDS = 2


def loopback_ip(name):
    """'1.1.1.1/32' -> '1.1.1.1'. The loopback IP is also the router's OSPF router ID."""
    return str(ipaddress.ip_interface(PLAN["routers"][name]["loopback"]).ip)


def neighbor_cases():
    """[(router, router ID it must see as a neighbor), ...] for every OSPF link."""
    cases = []
    for end_a, end_b in PLAN["links"]:
        a, b = end_a.split(":")[0], end_b.split(":")[0]
        if a in OSPF_ROUTERS and b in OSPF_ROUTERS:
            cases += [(a, loopback_ip(b)), (b, loopback_ip(a))]
    return cases


def loopback_cases():
    """[(router, another router's loopback), ...] for every pair of OSPF routers."""
    return [(a, loopback_ip(b)) for a in OSPF_ROUTERS for b in OSPF_ROUTERS if a != b]


def wait_for(check):
    """Run check() until it returns something true, or give up after about 60 seconds."""
    for _ in range(WAIT_ATTEMPTS):
        result = check()
        if result:
            return result
        time.sleep(WAIT_SECONDS)
    return check()


@pytest.mark.lab
@pytest.mark.parametrize("source, neighbor_id", neighbor_cases())
def test_ospf_neighbor_is_full(router, source, neighbor_id):
    def state():
        neighbors = router(source).vtysh_json("show ip ospf neighbor json").get("neighbors", {})
        entries = neighbors.get(neighbor_id, [])
        return entries[0]["nbrState"] if entries else None   # e.g. "Full/-"

    final = wait_for(lambda: (state() or "").startswith("Full") and state())
    assert final, (
        f"{source} has no Full OSPF neighbor {neighbor_id} after about 60 seconds "
        f"(state now: {state() or 'not a neighbor at all'})"
    )


@pytest.mark.lab
@pytest.mark.parametrize("source, target_ip", loopback_cases())
def test_route_to_loopback_comes_from_ospf(router, source, target_ip):
    # Since Day 5, BGP knows this route too, and BGP's copy is the one in use.
    # So we check that OSPF *has* a route, not that OSPF's route is the one picked.
    def protocols():
        routes = router(source).vtysh_json(f"show ip route {target_ip}/32 json")
        return [entry["protocol"] for entry in routes.get(f"{target_ip}/32", [])]  # e.g. ["ospf", "bgp"]

    wait_for(lambda: "ospf" in protocols())
    found = protocols()
    assert "ospf" in found, (
        f"{source} has no OSPF route to {target_ip}/32 "
        f"(found: {', '.join(found) if found else 'no route at all'})"
    )


@pytest.mark.lab
@pytest.mark.parametrize("source, target_ip", loopback_cases())
def test_ping_loopback_to_loopback(router, source, target_ip):
    own_ip = loopback_ip(source)
    # -I sends the ping FROM the loopback address, so the reply must come back to it too.
    wait_for(lambda: router(source).run("ping", "-c", "1", "-W", "1", "-I", own_ip, target_ip).returncode == 0)
    result = router(source).run("ping", "-c", "3", "-W", "2", "-I", own_ip, target_ip)
    assert result.returncode == 0, (
        f"{source} ({own_ip}) cannot reach {target_ip}.\nping output:\n{result.stdout}{result.stderr}"
    )

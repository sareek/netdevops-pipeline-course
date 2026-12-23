"""Day 5 lab tests: is BGP really working on the running routers?

Three checks, all built from network.yml:
    1. Each router's BGP session with the router at the other end of every cable is
       "Established" (= they've said hello, agreed on the numbers, and are swapping routes).
    2. Each router has received the other routers' loopbacks over BGP.
    3. For those loopbacks, the router uses BGP's route, not OSPF's: a route learned from
       another network (eBGP, distance 20) beats one learned inside (OSPF, distance 110).
"""
import ipaddress
import time

import pytest

from render import bgp_neighbors, load_plan

PLAN = load_plan()
BGP_ROUTERS = {name: r for name, r in PLAN["routers"].items() if "bgp" in r}

# BGP is slower to start than ping: give it up to 60 seconds, checking every 2.
WAIT_ATTEMPTS = 30
WAIT_SECONDS = 2


def loopback_ip(name):
    return str(ipaddress.ip_interface(PLAN["routers"][name]["loopback"]).ip)


def session_cases():
    """[(router, neighbor's IP, neighbor's name), ...] for every BGP cable."""
    return [(name, n["ip"], n["name"]) for name in BGP_ROUTERS for n in bgp_neighbors(PLAN, name)]


def loopback_cases():
    """[(router, another BGP router's loopback), ...]."""
    return [(a, loopback_ip(b)) for a in BGP_ROUTERS for b in BGP_ROUTERS if a != b]


def wait_for(check):
    """Run check() until it returns something true, or give up after about 60 seconds."""
    for _ in range(WAIT_ATTEMPTS):
        result = check()
        if result:
            return result
        time.sleep(WAIT_SECONDS)
    return check()


@pytest.mark.lab
@pytest.mark.parametrize("source, neighbor_ip, neighbor_name", session_cases())
def test_bgp_session_is_established(router, source, neighbor_ip, neighbor_name):
    def state():
        summary = router(source).vtysh_json("show bgp summary json")
        peer = summary.get("ipv4Unicast", {}).get("peers", {}).get(neighbor_ip)
        return peer["state"] if peer else None   # e.g. "Established"

    wait_for(lambda: state() == "Established")
    assert state() == "Established", (
        f"{source}'s BGP session with {neighbor_name} ({neighbor_ip}) is not Established "
        f"after about 60 seconds (state now: {state() or 'no such neighbor configured'})"
    )


@pytest.mark.lab
@pytest.mark.parametrize("source, target_ip", loopback_cases())
def test_bgp_receives_loopback(router, source, target_ip):
    prefix = f"{target_ip}/32"

    def received():
        table = router(source).vtysh_json("show bgp ipv4 unicast json")
        return prefix in table.get("routes", {})

    wait_for(received)
    assert received(), (
        f"{source} has not received {prefix} over BGP after about 60 seconds." + router(source).bgp_hint()
    )


@pytest.mark.lab
@pytest.mark.parametrize("source, target_ip", loopback_cases())
def test_bgp_route_wins_over_ospf(router, source, target_ip):
    prefix = f"{target_ip}/32"

    def in_use():
        entries = router(source).vtysh_json(f"show ip route {prefix} json").get(prefix, [])
        picked = [e for e in entries if e.get("selected")]
        return (picked[0]["protocol"], picked[0].get("distance")) if picked else None

    wait_for(lambda: in_use() == ("bgp", 20))
    assert in_use() == ("bgp", 20), (
        f"{source} should use the eBGP route to {prefix} (distance 20), "
        f"but uses: {in_use() or 'no route at all'}." + router(source).bgp_hint()
    )

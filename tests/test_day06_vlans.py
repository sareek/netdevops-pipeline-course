"""Day 6 lab tests: do the VLANs really work on the running lab?

Four checks, all built from network.yml:
    1. Each host reaches its gateway (r1's address in its VLAN).
    2. A host reaches a host in the OTHER VLAN, and the first stop on the way is its gateway:
       the two VLANs are separate, so traffic between them must go through the router.
    3. r2 has learned each VLAN's subnet from r1 over BGP (the Day 5 work, reused).
    4. r2 can reach each host.
"""
import ipaddress
import time

import pytest

from render import host_vlan, load_plan

PLAN = load_plan()
VLANS = PLAN.get("vlans", {})
HOSTS = PLAN.get("hosts", {})

# The switch, the VLAN ports and BGP need a little time after start-up.
WAIT_ATTEMPTS = 30
WAIT_SECONDS = 2


def ip_of(host):
    return str(ipaddress.ip_interface(HOSTS[host]["ip"]).ip)


def gateway_of(host):
    return str(ipaddress.ip_interface(VLANS[host_vlan(PLAN, host)]["gateway"]).ip)


def subnet_of(vlan):
    return str(ipaddress.ip_interface(VLANS[vlan]["gateway"]).network)


def wait_for(check):
    """Run check() until it returns something true, or give up after about 60 seconds."""
    for _ in range(WAIT_ATTEMPTS):
        result = check()
        if result:
            return result
        time.sleep(WAIT_SECONDS)
    return check()


def pings(box, target_ip):
    return box.run("ping", "-c", "1", "-W", "1", target_ip).returncode == 0


def other_vlan_cases():
    """[(host, a host in another VLAN), ...]"""
    return [(a, b) for a in HOSTS for b in HOSTS if host_vlan(PLAN, a) != host_vlan(PLAN, b)]


@pytest.mark.lab
@pytest.mark.parametrize("host", list(HOSTS))
def test_host_reaches_its_gateway(node, host):
    gateway = gateway_of(host)
    assert wait_for(lambda: pings(node(host), gateway)), (
        f"{host} ({ip_of(host)}, VLAN {host_vlan(PLAN, host)}) cannot reach its gateway {gateway}"
    )


@pytest.mark.lab
@pytest.mark.parametrize("source, target", other_vlan_cases())
def test_other_vlan_is_reached_through_the_gateway(node, source, target):
    target_ip = ip_of(target)
    assert wait_for(lambda: pings(node(source), target_ip)), (
        f"{source} cannot reach {target} ({target_ip}) in VLAN {host_vlan(PLAN, target)}"
    )
    # traceroute lists each stop on the way. -n: numbers only, -m 3: at most 3 stops,
    # -q 1: one try per stop, -w 2: wait 2 seconds for each answer.
    trace = node(source).run("traceroute", "-n", "-m", "3", "-q", "1", "-w", "2", target_ip)
    first_stop = next((line.split()[1] for line in trace.stdout.splitlines()
                       if line.strip().startswith("1 ")), None)
    assert first_stop == gateway_of(source), (
        f"{source}'s first stop to {target} should be its gateway {gateway_of(source)}, "
        f"not {first_stop}.\ntraceroute output:\n{trace.stdout}{trace.stderr}"
    )


@pytest.mark.lab
@pytest.mark.parametrize("vlan", list(VLANS))
def test_r2_learns_each_vlan_over_bgp(router, vlan):
    prefix = subnet_of(vlan)

    def protocol():
        entries = router("r2").vtysh_json(f"show ip route {prefix} json").get(prefix, [])
        picked = [e for e in entries if e.get("selected")]
        return picked[0]["protocol"] if picked else None

    wait_for(lambda: protocol() == "bgp")
    assert protocol() == "bgp", (
        f"r2 should learn VLAN {vlan}'s subnet {prefix} from r1 over BGP, "
        f"but found: {protocol() or 'no route at all'}." + router("r2").bgp_hint()
    )


@pytest.mark.lab
@pytest.mark.parametrize("host", list(HOSTS))
def test_r2_reaches_each_host(router, host):
    target_ip = ip_of(host)
    assert wait_for(lambda: pings(router("r2"), target_ip)), f"r2 cannot reach {host} ({target_ip})"

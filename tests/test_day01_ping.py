"""Ping test: can each router reach the router at the other end of every cable?

Since Day 2 the list of checks is built from network.yml instead of being typed in here.
For every link in the plan, e.g. [r1:eth1, r2:eth1], we get 2 checks:
    r1 pings r2's eth1 address, and r2 pings r1's eth1 address.
Add a link to network.yml and its ping checks appear by themselves.
"""
import ipaddress
import time

import pytest

from render import load_plan


def ping_cases():
    """Build [(router to ping from, IP it must reach), ...] from the plan's links."""
    plan = load_plan()
    cases = []
    for end_a, end_b in plan["links"]:
        router_a, port_a = end_a.split(":")   # "r1:eth1" -> "r1", "eth1"
        router_b, port_b = end_b.split(":")
        ip_a = ipaddress.ip_interface(plan["routers"][router_a]["interfaces"][port_a]["ip"]).ip
        ip_b = ipaddress.ip_interface(plan["routers"][router_b]["interfaces"][port_b]["ip"]).ip
        cases.append((router_a, str(ip_b)))  # a pings b
        cases.append((router_b, str(ip_a)))  # b pings a
    return cases


# A router that has just started needs a few seconds before it answers.
# So we try a single ping up to 10 times, 2 seconds apart (about 30 seconds at most).
WAIT_ATTEMPTS = 10
WAIT_SECONDS = 2


@pytest.mark.lab
@pytest.mark.parametrize("source, target_ip", ping_cases())
def test_ping(router, source, target_ip):
    # Step 1: wait until the first ping gets an answer (or we run out of attempts).
    for _ in range(WAIT_ATTEMPTS):
        if router(source).run("ping", "-c", "1", "-W", "1", target_ip).returncode == 0:
            break
        time.sleep(WAIT_SECONDS)

    # Step 2: the real check. Send 3 pings, wait at most 2 seconds for each reply.
    result = router(source).run("ping", "-c", "3", "-W", "2", target_ip)

    # ping exits with code 0 only when at least one reply came back.
    assert result.returncode == 0, (
        f"{source} cannot reach {target_ip}.\n"
        f"ping output:\n{result.stdout}{result.stderr}"
    )

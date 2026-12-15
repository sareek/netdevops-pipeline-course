"""Day 1 test: can the two routers reach each other over their cable?

Each line in CASES is one check:
    (router to ping from, IP address it must reach)

pytest runs the test once for every line, so this file is really 2 tests:
r1 -> r2 and r2 -> r1.
"""
import pytest

CASES = [
    ("r1", "10.0.12.2"),  # r1 pings r2's eth1 address
    ("r2", "10.0.12.1"),  # r2 pings r1's eth1 address
]


@pytest.mark.parametrize("source, target_ip", CASES)
def test_ping(router, source, target_ip):
    # Send 3 pings, wait at most 2 seconds for each reply.
    result = router(source).run("ping", "-c", "3", "-W", "2", target_ip)

    # ping exits with code 0 only when at least one reply came back.
    assert result.returncode == 0, (
        f"{source} cannot reach {target_ip}.\n"
        f"ping output:\n{result.stdout}{result.stderr}"
    )

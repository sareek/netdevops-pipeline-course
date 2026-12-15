"""Day 1 test: can the two routers reach each other over their cable?

Each line in CASES is one check:
    (router to ping from, IP address it must reach)

pytest runs the test once for every line, so this file is really 2 tests:
r1 -> r2 and r2 -> r1.
"""
import time

import pytest

CASES = [
    ("r1", "10.0.12.2"),  # r1 pings r2's eth1 address
    ("r2", "10.0.12.1"),  # r2 pings r1's eth1 address
]

# A router that has just started needs a few seconds before it answers.
# So we try a single ping up to 10 times, 2 seconds apart (about 30 seconds at most).
WAIT_ATTEMPTS = 10
WAIT_SECONDS = 2


@pytest.mark.parametrize("source, target_ip", CASES)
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

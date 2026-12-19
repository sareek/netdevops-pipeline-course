"""Shared helpers for the tests.

pytest loads this file automatically before running any test, so every
test file can use the `router` fixture defined here.
"""
import json
import subprocess

import pytest

# Containerlab names each container "clab-<lab name>-<node name>".
# Our lab is called "netlab" (see lab/topology.clab.yml), so router r1
# lives in a container called "clab-netlab-r1".
LAB_NAME = "netlab"


class Router:
    """A tiny helper that runs commands inside one lab box (a router, and since Day 6 a switch or host)."""

    def __init__(self, name):
        self.name = name
        self.container = f"clab-{LAB_NAME}-{name}"

    def run(self, *command):
        """Run a Linux command inside the router, e.g. run("ping", "-c", "3", "10.0.12.2")."""
        return subprocess.run(
            ["docker", "exec", self.container, *command],
            capture_output=True,
            text=True,
            timeout=60,
        )

    def vtysh(self, show_command):
        """Run a router CLI command, e.g. vtysh("show interface brief")."""
        return self.run("vtysh", "-c", show_command)

    def vtysh_json(self, show_command):
        """Run a router CLI command that ends in "json" and return it as Python data.

        Example: vtysh_json("show ip ospf neighbor json") -> {"neighbors": {...}}
        Machine-readable output is much safer to test than the text a human reads.
        """
        result = self.vtysh(show_command)
        assert result.returncode == 0, f"{self.name}: '{show_command}' failed: {result.stderr}"
        return json.loads(result.stdout or "{}")


@pytest.fixture
def router():
    """Give a test a way to talk to any router: router("r1").run("ping", ...)."""
    return Router


@pytest.fixture
def node():
    """Same helper for any box in the lab, not only routers: node("h10").run("ping", ...)."""
    return Router

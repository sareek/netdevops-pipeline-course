"""Turn the plan (network.yml) into router configs (lab/configs/<router>/frr.conf).

Usage:
    python3 scripts/render.py           # write the configs
    python3 scripts/render.py --check   # only check that the configs on disk are up to date

How it works, in 3 steps:
    1. Read network.yml into Python (a dictionary, like a nested list of labels and values).
    2. For each router, fill the blanks in templates/frr.conf.j2 with that router's values.
    3. Write the result to lab/configs/<router>/frr.conf (or, with --check, compare).
"""
import argparse
import ipaddress
import sys
from pathlib import Path

import yaml
from jinja2 import Environment, FileSystemLoader, StrictUndefined

ROOT = Path(__file__).resolve().parent.parent  # the repo folder
PLAN_FILE = ROOT / "network.yml"
TEMPLATE_DIR = ROOT / "templates"
CONFIG_DIR = ROOT / "lab" / "configs"


def load_plan(path=PLAN_FILE):
    """Read network.yml and return it as a Python dictionary."""
    with open(path) as f:
        return yaml.safe_load(f)


def bgp_neighbors(plan, name):
    """Who router `name` talks BGP with: the BGP router at the other end of each of its cables.

    Returns a list like [{"name": "r2", "ip": "10.0.12.2", "asn": 65002}].
    The neighbor's IP is the address on ITS port of the shared cable, so the
    two routers can reach each other without any routing at all.
    """
    neighbors = []
    for end_a, end_b in plan["links"]:
        for here, there in ((end_a, end_b), (end_b, end_a)):
            if here.split(":")[0] != name:
                continue
            other_name, other_port = there.split(":")
            other = plan["routers"][other_name]
            if "bgp" not in other:
                continue
            ip = ipaddress.ip_interface(other["interfaces"][other_port]["ip"]).ip
            neighbors.append({"name": other_name, "ip": str(ip), "asn": other["bgp"]["asn"]})
    return neighbors


def render_all(plan):
    """Return {router name: config text} for every router in the plan."""
    env = Environment(
        loader=FileSystemLoader(TEMPLATE_DIR),
        trim_blocks=True,      # remove the newline after a {% ... %} line
        lstrip_blocks=True,    # remove spaces before a {% ... %} line
        keep_trailing_newline=True,  # end the file with a newline, like a hand-written one
        undefined=StrictUndefined,  # a missing value is an error, not an empty blank
    )
    template = env.get_template("frr.conf.j2")
    return {
        name: template.render(name=name, router=router,
                              bgp_neighbors=bgp_neighbors(plan, name))
        for name, router in plan["routers"].items()
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true",
                        help="don't write; fail if any config on disk is out of date")
    args = parser.parse_args()

    configs = render_all(load_plan())
    out_of_date = []
    for name, text in configs.items():
        path = CONFIG_DIR / name / "frr.conf"
        if args.check:
            if not path.exists() or path.read_text() != text:
                out_of_date.append(str(path.relative_to(ROOT)))
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
            print(f"wrote {path.relative_to(ROOT)}")

    if out_of_date:
        print("These configs don't match network.yml. Run 'make render':")
        for p in out_of_date:
            print(f"  {p}")
        return 1
    if args.check:
        print(f"all {len(configs)} configs match network.yml")
    return 0


if __name__ == "__main__":
    sys.exit(main())

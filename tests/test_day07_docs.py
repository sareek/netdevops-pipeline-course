"""Day 7 offline tests: keep the docs as correct as the network.

Docs go wrong quietly: a lesson file gets renamed and its link breaks, or the plan changes and
the diagram still shows the old network. Nobody notices until a reader gets lost. These tests
treat the docs like code: if they don't match the repo, "make check" fails.
"""
import ipaddress
import re

from render import ROOT, load_plan

PLAN = load_plan()
README = (ROOT / "README.md").read_text()
LESSONS = sorted((ROOT / "docs" / "lessons").glob("day-*.md"))

# A Markdown link looks like [words](target). We want the target.
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")


# Code (```blocks``` and `inline code`) shows examples, not real links, so it's skipped.
CODE = re.compile(r"```.*?```|`[^`\n]*`", re.S)


def markdown_files():
    """Every Markdown file a reader is likely to open."""
    return [ROOT / "README.md", ROOT / "PLAN.md", ROOT / "CHANGELOG.md", *sorted((ROOT / "docs").rglob("*.md"))]


def test_every_link_to_a_file_in_the_repo_works():
    broken = []
    for md in markdown_files():
        for target in LINK.findall(CODE.sub("", md.read_text())):
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue   # web links and links to a heading on the same page aren't checked here
            path = target.split("#")[0]   # "day-01.md#steps" -> "day-01.md"
            if not (md.parent / path).exists():
                broken.append(f"{md.relative_to(ROOT)} links to {target}, which doesn't exist")
    assert not broken, "Broken links:\n" + "\n".join(broken)


def test_course_map_links_every_lesson():
    linked = set(re.findall(r"\(docs/lessons/(day-\d\d\.md)\)", README))
    on_disk = {lesson.name for lesson in LESSONS}
    assert on_disk <= linked, f"Lessons missing from the README course map: {sorted(on_disk - linked)}"


def test_every_lesson_has_the_standard_parts():
    # The parts every lesson promises (see "How to follow the course" in the README).
    for lesson in LESSONS:
        day = int(lesson.stem.split("-")[1])          # "day-04" -> 4
        text = lesson.read_text()
        for heading in ("## Goal", "## New words", "## Steps", "## Try it yourself",
                        "## Check questions", f"## How Day {day} was saved in Git"):
            assert heading in text, f"{lesson.name} has no '{heading}' section"


def mermaid_diagram():
    match = re.search(r"```mermaid\n(.*?)```", README, re.S)
    assert match, "The README has no ```mermaid diagram"
    return match.group(1)


def test_diagram_shows_every_box_in_the_plan():
    diagram = mermaid_diagram()
    expected = []
    for name, router in PLAN["routers"].items():
        expected += [name, str(ipaddress.ip_interface(router["loopback"]).ip)]
        expected += [str(ipaddress.ip_interface(i["ip"]).ip) for i in router["interfaces"].values()]
        if "bgp" in router:
            expected.append(f"AS {router['bgp']['asn']}")
    for name, host in PLAN.get("hosts", {}).items():
        expected += [name, str(ipaddress.ip_interface(host["ip"]).ip)]
    expected += list(PLAN.get("switches", {}))
    for vlan, v in PLAN.get("vlans", {}).items():
        expected += [f"VLAN {vlan}", str(ipaddress.ip_interface(v["gateway"]).ip)]
    missing = [item for item in expected if not re.search(rf"(?<![\w.]){re.escape(item)}(?![\w.])", diagram)]
    assert not missing, (
        f"The README diagram doesn't show {', '.join(missing)} from network.yml. "
        "Update the ```mermaid block in README.md"
    )

"""Day 5 offline tests: check the BGP part of the plan, before any router starts.

BGP is picky: each router must know the other side's network number (ASN), and
two routers on one cable only swap routes the "between networks" way (eBGP) when
their numbers differ. These tests catch a mistake in about 1 second.
"""
import ipaddress

from render import load_plan

PLAN = load_plan()
BGP_ROUTERS = {name: r for name, r in PLAN["routers"].items() if "bgp" in r}

# Numbers set aside for private use, like 10.x.x.x for IP addresses.
# Labs and companies use these; the public internet doesn't.
PRIVATE_ASN_FIRST, PRIVATE_ASN_LAST = 64512, 65534


def test_asns_are_private_whole_numbers():
    for name, router in BGP_ROUTERS.items():
        asn = router["bgp"].get("asn")
        assert isinstance(asn, int) and PRIVATE_ASN_FIRST <= asn <= PRIVATE_ASN_LAST, (
            f"{name}: bgp asn must be a whole number from {PRIVATE_ASN_FIRST} to "
            f"{PRIVATE_ASN_LAST} (the private range), not {asn!r}"
        )


def test_both_ends_of_a_link_run_bgp():
    for end_a, end_b in PLAN["links"]:
        a, b = end_a.split(":")[0], end_b.split(":")[0]
        if (a in BGP_ROUTERS) != (b in BGP_ROUTERS):
            on, off = (a, b) if a in BGP_ROUTERS else (b, a)
            raise AssertionError(
                f"{on} runs BGP but {off} doesn't: {on} would wait forever for a BGP neighbor on that cable"
            )


def test_both_ends_of_a_link_use_different_asns():
    for end_a, end_b in PLAN["links"]:
        a, b = end_a.split(":")[0], end_b.split(":")[0]
        if a in BGP_ROUTERS and b in BGP_ROUTERS:
            asn_a, asn_b = BGP_ROUTERS[a]["bgp"]["asn"], BGP_ROUTERS[b]["bgp"]["asn"]
            assert asn_a != asn_b, (
                f"{a} and {b} both use ASN {asn_a}: in this course each router plays its own network, "
                "so the two ends of a cable need different ASNs (eBGP)"
            )


def test_every_bgp_router_has_a_loopback_to_announce():
    for name, router in BGP_ROUTERS.items():
        loopback = router.get("loopback")
        assert loopback, f"{name} runs BGP but has no loopback to announce"
        assert ipaddress.ip_interface(loopback).network.prefixlen == 32, (
            f"{name}: loopback {loopback} should be a single address, ending in /32"
        )

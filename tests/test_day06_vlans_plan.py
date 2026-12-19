"""Day 6 offline tests: check the VLAN part of the plan, before any box starts.

The classic VLAN mistakes are a host plugged into a port in the wrong VLAN, a typo in a
VLAN number, or a gateway in the wrong subnet. Each one fails here in about 1 second.
"""
import ipaddress

from render import CONFIG_DIR, host_vlan, load_plan, render_setup_scripts

PLAN = load_plan()
VLANS = PLAN.get("vlans", {})
HOSTS = PLAN.get("hosts", {})
SWITCHES = PLAN.get("switches", {})


def subnet(vlan):
    return ipaddress.ip_interface(VLANS[vlan]["gateway"]).network


def test_vlan_numbers_are_1_to_4094():
    # VLAN numbers are 12 bits in the frame's tag: 0 and 4095 are reserved, so 1 to 4094.
    for vlan in VLANS:
        assert isinstance(vlan, int) and 1 <= vlan <= 4094, (
            f"VLAN {vlan!r}: a VLAN number must be a whole number from 1 to 4094"
        )


def test_no_two_vlans_share_a_subnet():
    seen = {}
    for vlan in VLANS:
        net = subnet(vlan)
        for other, other_net in seen.items():
            assert not net.overlaps(other_net), (
                f"VLAN {vlan} ({net}) overlaps VLAN {other} ({other_net}): each VLAN needs its own subnet"
            )
        seen[vlan] = net


def test_vlan_subnets_dont_overlap_the_router_links():
    for vlan in VLANS:
        for name, router in PLAN["routers"].items():
            for port, intf in router["interfaces"].items():
                link_net = ipaddress.ip_interface(intf["ip"]).network
                assert not subnet(vlan).overlaps(link_net), (
                    f"VLAN {vlan} ({subnet(vlan)}) overlaps {name}:{port} ({link_net})"
                )


def test_switch_ports_only_use_vlans_from_the_plan():
    for switch, ports in SWITCHES.items():
        for port, p in ports.items():
            used = [p["access"]] if "access" in p else p.get("trunk", [])
            assert used, f"{switch}:{port} needs either 'access: <VLAN>' or 'trunk: [VLANs]'"
            for vlan in used:
                assert vlan in VLANS, (
                    f"{switch}:{port} uses VLAN {vlan}, but there's no VLAN {vlan} under 'vlans' in the plan"
                )


def test_every_host_is_plugged_into_an_access_port():
    for host in HOSTS:
        assert host_vlan(PLAN, host) is not None, (
            f"{host} isn't plugged into any switch access port, so it's in no VLAN"
        )


def test_every_host_ip_is_inside_its_vlans_subnet():
    for host, h in HOSTS.items():
        vlan = host_vlan(PLAN, host)
        ip = ipaddress.ip_interface(h["ip"])
        gateway = ipaddress.ip_interface(VLANS[vlan]["gateway"])
        assert ip.network == gateway.network, (
            f"{host} ({ip}) is plugged into a VLAN {vlan} port, but VLAN {vlan} is {gateway.network}: "
            f"wrong port, or wrong address, so {host} couldn't talk to anything in that VLAN"
        )
        assert ip.ip != gateway.ip, f"{host} has the same address as its gateway, {ip.ip}"


def test_no_two_hosts_have_the_same_ip():
    seen = {}
    for host, h in HOSTS.items():
        ip = ipaddress.ip_interface(h["ip"]).ip
        assert ip not in seen, f"{ip} is on both {seen[ip]} and {host}"
        seen[ip] = host


def test_setup_scripts_on_disk_match_the_plan():
    # Like Day 2's frr.conf check, for the generated setup.sh files.
    for name, text in render_setup_scripts(PLAN).items():
        path = CONFIG_DIR / name / "setup.sh"
        assert path.exists() and path.read_text() == text, f"{name}/setup.sh is out of date. Run: make render"

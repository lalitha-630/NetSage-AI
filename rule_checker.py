import csv
import re
from pathlib import Path


DATA_FILE = Path("data/cases.csv")


def check_case(case):
    """
    Deterministic rule checker for common Cisco network
    troubleshooting faults.

    This checker:
    - Does not use AI.
    - Does not modify network configurations.
    - Examines the supplied symptom, topology note,
      and show-command evidence.
    """

    text = " ".join([
        case.get("symptom", ""),
        case.get("topology_note", ""),
        case.get("show_outputs", "")
    ]).lower()

    findings = []

    # =========================================================
    # VLAN
    # =========================================================

    if (
        "wrong vlan" in text
        or "assigned to vlan 20" in text
        or "access vlan: 20" in text
        or "expected vlan" in text
    ):
        findings.append(
            "VLAN indicator: access port may be assigned to the wrong VLAN."
        )

    if (
        "not in the allowed vlan list" in text
        or "not allowed on the trunk" in text
    ):
        findings.append(
            "Trunk indicator: required VLAN is not allowed on the trunk."
        )

    if "native vlan mismatch" in text:
        findings.append(
            "Trunk indicator: native VLAN mismatch detected."
        )

    # =========================================================
    # GATEWAY
    # =========================================================

    if (
        "incorrect default gateway" in text
        or "gateway configured as" in text
        or "does not match the router interface" in text
        or "gateway does not match" in text
        or "router lan interface" in text
    ):
        findings.append(
            "Gateway indicator: default gateway does not match "
            "the expected router interface."
        )

    # =========================================================
    # DHCP
    # =========================================================

    if re.search(r"169\.254\.", text):
        findings.append(
            "DHCP indicator: APIPA address detected."
        )

    if (
        "no ip helper-address" in text
        or "dhcp relay/helper" in text
        or "helper address is missing" in text
    ):
        findings.append(
            "DHCP indicator: DHCP relay/helper address is missing."
        )

    if (
        "wrong subnet" in text
        or "wrong network" in text
        or "expected client network" in text
    ):
        findings.append(
            "DHCP indicator: DHCP pool may be configured "
            "for the wrong network."
        )

    if (
        "no usable addresses" in text
        or "100% of addresses" in text
        or "already allocated" in text
    ):
        findings.append(
            "DHCP indicator: DHCP pool has no usable addresses."
        )

    # =========================================================
    # DNS
    # =========================================================

    if (
        "dns server" in text
        and (
            "timed out" in text
            or "unreachable" in text
        )
    ):
        findings.append(
            "DNS indicator: DNS server may be unreachable."
        )

    if (
        "incorrect dns" in text
        or "wrong internal address" in text
    ):
        findings.append(
            "DNS indicator: DNS record may contain "
            "an incorrect address."
        )

    if (
        "address: 192.168.10.99" in text
        and "expected: 192.168.10.50" in text
    ):
        findings.append(
            "DNS indicator: resolved address does not match "
            "the expected server address."
        )

    # =========================================================
    # ROUTING
    # =========================================================

    if (
        "no entry for" in text
        or "route to the remote network is missing" in text
    ):
        findings.append(
            "Routing indicator: route to the destination "
            "network may be missing."
        )

    if (
        "outgoing interface down/down" in text
        or "next-hop path" in text
    ):
        findings.append(
            "Routing indicator: next-hop path or outgoing "
            "interface may be down."
        )

    if (
        "different ospf areas" in text
        or "ospf area configuration mismatch" in text
    ):
        findings.append(
            "OSPF indicator: OSPF area mismatch detected."
        )

    if "passive-interface" in text:
        findings.append(
            "OSPF indicator: interface may be configured as passive."
        )

    if (
        "next hop 10.2.2.2" in text
        and "ping 10.2.2.2 fails" in text
    ):
        findings.append(
            "Routing indicator: learned next-hop is unreachable."
        )

    # =========================================================
    # ACL
    # =========================================================

    if (
        "deny tcp" in text
        or "access-lists → deny" in text
        or "acl explicitly denies" in text
        or "acl blocks" in text
    ):
        findings.append(
            "ACL indicator: an ACL deny rule may be blocking "
            "the traffic."
        )

    if (
        "guest-to-corporate isolation acl is missing" in text
        or "no deny rule from guest vlan" in text
    ):
        findings.append(
            "ACL indicator: guest-to-corporate isolation "
            "rule is missing."
        )

    # =========================================================
    # NAT
    # =========================================================

    if (
        "no nat overload rule" in text
        or "nat/pat overload configuration is missing" in text
    ):
        findings.append(
            "NAT indicator: NAT/PAT overload configuration "
            "may be missing."
        )

    if (
        "static nat configured only" in text
        or "static nat was configured" in text
    ):
        findings.append(
            "NAT indicator: static NAT may be insufficient "
            "for multiple clients."
        )

    if (
        "no ip nat inside" in text
        or "nat inside interface role is missing" in text
    ):
        findings.append(
            "NAT indicator: NAT inside interface role is missing."
        )

    # =========================================================
    # WIRELESS
    # =========================================================

    if (
        "wireless client vlan is not being carried" in text
        or "vlan 50 is not allowed" in text
    ):
        findings.append(
            "Wireless/VLAN indicator: wireless client VLAN "
            "is not carried across the trunk."
        )

    if (
        "guest wireless isolation rule is missing" in text
    ):
        findings.append(
            "Wireless security indicator: guest isolation "
            "rule is missing."
        )

    if (
        "wpa2" in text
        and "differs from the client profile" in text
    ):
        findings.append(
            "Wireless indicator: authentication credentials "
            "do not match."
        )

    # =========================================================
    # INTERFACE
    # =========================================================

    if (
        "administratively down" in text
        or "administratively down/down" in text
    ):
        findings.append(
            "Interface indicator: interface is administratively down."
        )

    return findings


def main():
    """
    Load all troubleshooting cases from cases.csv
    and run deterministic checks.
    """

    if not DATA_FILE.exists():
        print(f"ERROR: {DATA_FILE} not found.")
        return

    with open(
        DATA_FILE,
        newline="",
        encoding="utf-8-sig"
    ) as file:

        cases = list(csv.DictReader(file))

    print("=" * 70)
    print("NetSage AI - Deterministic Rule Checker")
    print("=" * 70)

    print(f"Cases loaded: {len(cases)}")
    print()

    total_findings = 0
    cases_with_findings = 0

    for case in cases:

        findings = check_case(case)

        print(
            f"{case['case_id']} | "
            f"{case['concept_tag']} | "
            f"{case['severity']}"
        )

        print(
            f"Symptom: {case['symptom']}"
        )

        if findings:

            cases_with_findings += 1

            for finding in findings:
                print(f"  [FOUND] {finding}")
                total_findings += 1

        else:

            print(
                "  [INFO] No deterministic rule triggered."
            )

        print("-" * 70)

    print()

    print(f"Cases loaded: {len(cases)}")
    print(
        f"Cases with findings: "
        f"{cases_with_findings}"
    )
    print(
        f"Total rule findings: "
        f"{total_findings}"
    )


if __name__ == "__main__":
    main()
"""Parse classic PCAP captures and write annotated protocol evidence.

    python annotate_captures.py --captures captures --output captures

Produces ANNOTATED.md, copies/converts to .pcapng when possible, and a packet table.
"""

from __future__ import annotations

import argparse
import struct
from pathlib import Path

ETH_IP = 0x0800
IP_OSPF = 89
IP_UDP = 17
RIP_PORT = 520
OSPF_TYPES = {1: "Hello", 2: "DB Description", 3: "LS Request", 4: "LS Update", 5: "LS Ack"}
RIP_CMDS = {1: "Request", 2: "Response"}


def read_pcap(path: Path) -> list[dict]:
    data = path.read_bytes()
    if len(data) < 24:
        raise ValueError(f"{path} is too short to be a pcap")
    magic = struct.unpack("<I", data[:4])[0]
    endian = "<" if magic in (0xA1B2C3D4, 0xA1B23C4D) else ">"
    offset = 24
    packets = []
    index = 1
    while offset + 16 <= len(data):
        ts_sec, ts_usec, incl_len, orig_len = struct.unpack(endian + "IIII", data[offset:offset + 16])
        offset += 16
        frame = data[offset:offset + incl_len]
        offset += incl_len
        packets.append(parse_frame(index, ts_sec, ts_usec, incl_len, orig_len, frame))
        index += 1
    return packets


def parse_frame(index: int, ts_sec: int, ts_usec: int, incl_len: int, orig_len: int, frame: bytes) -> dict:
    info = {
        "no": index, "time": f"{ts_sec}.{ts_usec:06d}", "bytes": incl_len, "wire": orig_len,
        "src": "-", "dst": "-", "protocol": "other", "type": "-", "detail": "",
    }
    if len(frame) < 34:
        info["detail"] = "truncated frame"
        return info
    ethertype = struct.unpack("!H", frame[12:14])[0]
    if ethertype != ETH_IP:
        info["protocol"] = f"ethertype 0x{ethertype:04x}"
        return info
    ihl = (frame[14] & 0x0F) * 4
    proto = frame[23]
    src = ".".join(str(b) for b in frame[26:30])
    dst = ".".join(str(b) for b in frame[30:34])
    info["src"], info["dst"] = src, dst
    payload = frame[14 + ihl:]
    if proto == IP_OSPF and len(payload) >= 16:
        ospf_type = payload[1]
        router_id = ".".join(str(b) for b in payload[4:8])
        area = ".".join(str(b) for b in payload[8:12])
        info["protocol"] = "OSPF"
        info["type"] = OSPF_TYPES.get(ospf_type, str(ospf_type))
        info["detail"] = f"router-id {router_id}, area {area}, IP proto 89"
    elif proto == IP_UDP and len(payload) >= 8:
        sport, dport, length, _ = struct.unpack("!HHHH", payload[:8])
        rip = payload[8:]
        if RIP_PORT in (sport, dport) and len(rip) >= 4:
            cmd, version = rip[0], rip[1]
            entries = max(0, (len(rip) - 4) // 20)
            info["protocol"] = "RIP"
            info["type"] = f"v{version} {RIP_CMDS.get(cmd, str(cmd))}"
            info["detail"] = f"UDP {sport}->{dport}, {entries} RTE(s), length {length}"
        else:
            info["protocol"] = "UDP"
            info["detail"] = f"{sport}->{dport} len={length}"
    else:
        info["protocol"] = f"IP proto {proto}"
    return info


def write_pcapng(pcap_path: Path, out_path: Path) -> None:
    """Wrap classic pcap packets in a minimal pcapng file (SHB + IDB + EPB)."""
    data = pcap_path.read_bytes()
    magic = struct.unpack("<I", data[:4])[0]
    endian = "<" if magic in (0xA1B2C3D4, 0xA1B23C4D) else ">"
    linktype = struct.unpack(endian + "H", data[20:22])[0]
    snaplen = struct.unpack(endian + "I", data[16:20])[0]
    packets = []
    offset = 24
    while offset + 16 <= len(data):
        ts_sec, ts_usec, incl_len, orig_len = struct.unpack(endian + "IIII", data[offset:offset + 16])
        offset += 16
        frame = data[offset:offset + incl_len]
        offset += incl_len
        packets.append((ts_sec, ts_usec, incl_len, orig_len, frame))

    def block(kind: int, body: bytes) -> bytes:
        padded = body + b"\x00" * ((4 - (len(body) % 4)) % 4)
        total = 12 + len(padded)
        return struct.pack("<II", kind, total) + padded + struct.pack("<I", total)

    idb_body = struct.pack("<HHI", linktype, 0, snaplen)
    out = bytearray()
    out += block(0x0A0D0D0A, struct.pack("<IHHQ", 0x1A2B3C4D, 1, 0, 0xFFFFFFFFFFFFFFFF))
    out += block(1, idb_body)
    for ts_sec, ts_usec, incl_len, orig_len, frame in packets:
        ts = ts_sec * 1_000_000 + ts_usec
        high, low = (ts >> 32) & 0xFFFFFFFF, ts & 0xFFFFFFFF
        body = struct.pack("<IIII", 0, high, low, incl_len) + struct.pack("<I", orig_len) + frame
        out += block(6, body)
    out_path.write_bytes(out)


def write_markdown(files: list[tuple[Path, list[dict]]], path: Path) -> None:
    lines = [
        "# Annotated packet captures",
        "",
        "These notes identify protocol, addresses and message types in the FRR lab traces.",
        "Open the `.pcap` / `.pcapng` files in Wireshark and apply display filters `ospf` or `rip`.",
        "",
    ]
    for file, packets in files:
        lines += [f"## {file.name}", "", f"Packets: **{len(packets)}**", "",
                  "| No. | Time | Bytes | Src | Dst | Protocol | Type | Fields |",
                  "|---:|---|---:|---|---|---|---|---|"]
        for p in packets:
            lines.append(
                f"| {p['no']} | {p['time']} | {p['bytes']} | `{p['src']}` | `{p['dst']}` | "
                f"{p['protocol']} | {p['type']} | {p['detail']} |"
            )
        lines.append("")
        if packets:
            first = packets[0]
            lines += [
                f"**Packet 1 annotation.** Source `{first['src']}` → destination `{first['dst']}` "
                f"is {first['protocol']} {first['type']}. {first['detail']}.",
                "",
            ]
    path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--captures", default="captures")
    parser.add_argument("--output", default="captures")
    args = parser.parse_args()
    src, out = Path(args.captures), Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    files = []
    for pcap in sorted(src.glob("*.pcap")):
        packets = read_pcap(pcap)
        files.append((pcap, packets))
        pcapng = out / (pcap.stem + ".pcapng")
        write_pcapng(pcap, pcapng)
        print(f"{pcap.name}: {len(packets)} packets -> {pcapng.name}")
    if files:
        write_markdown(files, out / "ANNOTATED.md")
        print(f"Wrote {out / 'ANNOTATED.md'}")


if __name__ == "__main__":
    main()

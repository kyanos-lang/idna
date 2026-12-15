#!/usr/bin/env python3
"""Generate packed UTS #46 / NFC / Bidi tables for the idna package (Unicode 15.1.0)."""
from __future__ import annotations

import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUT = ROOT / "src" / "generated"

STATUS = {
    "valid": 0,
    "mapped": 1,
    "deviation": 2,
    "disallowed": 3,
    "ignored": 4,
    "disallowed_STD3_valid": 5,
    "disallowed_STD3_mapped": 6,
}

BIDI = {
    "L": 0,
    "R": 1,
    "AL": 2,
    "AN": 3,
    "EN": 4,
    "ES": 5,
    "CS": 6,
    "ET": 7,
    "ON": 8,
    "BN": 9,
    "NSM": 10,
    "B": 11,
    "S": 12,
    "WS": 13,
    "LRO": 14,
    "LRE": 15,
    "RLO": 16,
    "RLE": 17,
    "PDF": 18,
    "LRI": 19,
    "RLI": 20,
    "FSI": 21,
    "PDI": 22,
}

# Unicode Joining_Type (DerivedJoiningType.txt). Default for unlisted = U (0).
JOINING = {
    "U": 0,  # Non_Joining
    "L": 1,  # Left_Joining
    "R": 2,  # Right_Joining
    "D": 3,  # Dual_Joining
    "C": 4,  # Join_Causing
    "T": 5,  # Transparent
}


def parse_cp(tok: str) -> int:
    return int(tok.strip(), 16)


def parse_range(field: str) -> tuple[int, int]:
    field = field.strip()
    if ".." in field:
        a, b = field.split("..", 1)
        return parse_cp(a), parse_cp(b)
    c = parse_cp(field)
    return c, c


def load_mapping() -> tuple[list[tuple[int, int, int, int, int]], list[int]]:
    raw_rows: list[tuple[int, int, int, list[int]]] = []
    for line in (DATA / "IdnaMappingTable.txt").read_text(encoding="utf-8").splitlines():
        raw = line.split("#", 1)[0].strip()
        if not raw:
            continue
        parts = [p.strip() for p in raw.split(";")]
        lo, hi = parse_range(parts[0])
        st = STATUS[parts[1]]
        mapped: list[int] = []
        if len(parts) > 2 and parts[2]:
            mapped = [parse_cp(x) for x in parts[2].split()]
        raw_rows.append((lo, hi, st, mapped))
    payload: list[int] = []
    out_rows: list[tuple[int, int, int, int, int]] = []
    for lo, hi, st, mapped in raw_rows:
        off = len(payload)
        payload.extend(mapped)
        out_rows.append((lo, hi, st, off, len(mapped)))
    return out_rows, payload


def write_mapping(rows, payload: list[int]) -> None:
    # magic U46M, ver=1, nrow, npayload, rows(12B), payload u32s
    buf = bytearray()
    buf += b"U46M"
    buf += struct.pack("<HII", 1, len(rows), len(payload))
    for lo, hi, st, off, mlen in rows:
        if off > 0xFFFF or mlen > 0xFF:
            raise SystemExit(f"map overflow off={off} len={mlen}")
        buf += struct.pack("<IIBBH", lo, hi, st, mlen, off)
    for cp in payload:
        buf += struct.pack("<I", cp)
    (OUT / "uts46_map.bin").write_bytes(buf)
    print(f"uts46_map.bin: {len(rows)} rows, {len(payload)} map cps, {len(buf)} bytes")


def load_bidi() -> list[tuple[int, int, int]]:
    rows: list[tuple[int, int, int]] = []
    for line in (DATA / "DerivedBidiClass.txt").read_text(encoding="utf-8").splitlines():
        raw = line.split("#", 1)[0].strip()
        if not raw or ";" not in raw:
            continue
        left, right = raw.split(";", 1)
        cls = right.strip().split()[0]
        if cls not in BIDI:
            continue
        lo, hi = parse_range(left)
        rows.append((lo, hi, BIDI[cls]))
    rows.sort()
    return rows


def write_bidi(rows: list[tuple[int, int, int]]) -> None:
    buf = bytearray(b"U46B")
    buf += struct.pack("<HI", 1, len(rows))
    for lo, hi, cls in rows:
        buf += struct.pack("<IIB", lo, hi, cls)
        buf += b"\0\0\0"  # pad to 12
    (OUT / "bidi.bin").write_bytes(buf)
    print(f"bidi.bin: {len(rows)} rows, {len(buf)} bytes")


def load_joining() -> list[tuple[int, int, int]]:
    rows: list[tuple[int, int, int]] = []
    path = DATA / "DerivedJoiningType.txt"
    for line in path.read_text(encoding="utf-8").splitlines():
        raw = line.split("#", 1)[0].strip()
        if not raw or ";" not in raw:
            continue
        left, right = raw.split(";", 1)
        jt = right.strip().split()[0]
        if jt not in JOINING:
            raise SystemExit(f"unknown Joining_Type {jt!r}")
        lo, hi = parse_range(left)
        rows.append((lo, hi, JOINING[jt]))
    rows.sort()
    return rows


def write_joining(rows: list[tuple[int, int, int]]) -> None:
    # Same layout as bidi.bin: magic U46J, ver=1, nrow, rows(12B each).
    buf = bytearray(b"U46J")
    buf += struct.pack("<HI", 1, len(rows))
    for lo, hi, jt in rows:
        buf += struct.pack("<IIB", lo, hi, jt)
        buf += b"\0\0\0"
    (OUT / "joining.bin").write_bytes(buf)
    print(f"joining.bin: {len(rows)} rows, {len(buf)} bytes")


def load_unicode_data():
    """Return ccc, canon_decomp, composition dict."""
    ccc: dict[int, int] = {}
    decomp: dict[int, list[int]] = {}
    exclusions: set[int] = set()
    for line in (DATA / "CompositionExclusions.txt").read_text(encoding="utf-8").splitlines():
        raw = line.split("#", 1)[0].strip()
        if not raw:
            continue
        exclusions.add(parse_cp(raw.split()[0]))

    for line in (DATA / "UnicodeData.txt").read_text(encoding="utf-8").splitlines():
        parts = line.split(";")
        if len(parts) < 6:
            continue
        cp = parse_cp(parts[0])
        cc = int(parts[3] or "0")
        if cc:
            ccc[cp] = cc
        dm = parts[5]
        if not dm or dm.startswith("<"):
            # compatibility decomposition — skip for NFC (canonical only)
            continue
        seq = [parse_cp(x) for x in dm.split()]
        decomp[cp] = seq

    # Full canonical decomposition (recursive)
    def full_decomp(cp: int) -> list[int]:
        if cp not in decomp:
            return [cp]
        out: list[int] = []
        for p in decomp[cp]:
            out.extend(full_decomp(p))
        return out

    full: dict[int, list[int]] = {cp: full_decomp(cp) for cp in decomp}

    # Primary composites: starter + non-starter -> composed
    comp: dict[tuple[int, int], int] = {}
    for cp, seq in decomp.items():
        if cp in exclusions:
            continue
        if len(seq) != 2:
            continue
        a, b = seq
        if ccc.get(a, 0) != 0:
            continue
        # b can be starter or combining
        comp[(a, b)] = cp

    return ccc, full, comp


def write_nfc(ccc: dict[int, int], decomp: dict[int, list[int]], comp: dict[tuple[int, int], int]) -> None:
    # Pack CCC as ranges
    ccc_items = sorted(ccc.items())
    ccc_ranges: list[tuple[int, int, int]] = []
    if ccc_items:
        lo = hi = ccc_items[0][0]
        val = ccc_items[0][1]
        for cp, v in ccc_items[1:]:
            if cp == hi + 1 and v == val:
                hi = cp
            else:
                ccc_ranges.append((lo, hi, val))
                lo = hi = cp
                val = v
        ccc_ranges.append((lo, hi, val))

    decomp_list = sorted(decomp.items())
    payload: list[int] = []
    decomp_index: list[tuple[int, int, int]] = []  # cp, off, len
    for cp, seq in decomp_list:
        off = len(payload)
        payload.extend(seq)
        decomp_index.append((cp, off, len(seq)))

    comp_list = sorted(comp.items())  # ((a,b), c)

    buf = bytearray(b"U46N")
    buf += struct.pack(
        "<HIIII",
        1,
        len(ccc_ranges),
        len(decomp_index),
        len(comp_list),
        len(payload),
    )
    for lo, hi, val in ccc_ranges:
        buf += struct.pack("<IIB", lo, hi, val)
        buf += b"\0\0\0"
    for cp, off, ln in decomp_index:
        if off > 0xFFFF or ln > 0xFF:
            raise SystemExit(f"decomp overflow {cp}")
        buf += struct.pack("<IHB", cp, off, ln)
        buf += b"\0"  # 8 bytes
    for (a, b), c in comp_list:
        buf += struct.pack("<III", a, b, c)
    for cp in payload:
        buf += struct.pack("<I", cp)
    (OUT / "nfc.bin").write_bytes(buf)
    print(
        f"nfc.bin: ccc_ranges={len(ccc_ranges)} decomp={len(decomp_index)} "
        f"comp={len(comp_list)} payload={len(payload)} bytes={len(buf)}"
    )


def load_marks() -> list[tuple[int, int]]:
    """General_Category Mark (Mn/Mc/Me) ranges for UTS #46 V5."""
    cps: list[int] = []
    for line in (DATA / "UnicodeData.txt").read_text(encoding="utf-8").splitlines():
        parts = line.split(";")
        if len(parts) < 3:
            continue
        if parts[2] in ("Mn", "Mc", "Me"):
            cps.append(parse_cp(parts[0]))
    cps.sort()
    ranges: list[tuple[int, int]] = []
    if not cps:
        return ranges
    lo = hi = cps[0]
    for cp in cps[1:]:
        if cp == hi + 1:
            hi = cp
        else:
            ranges.append((lo, hi))
            lo = hi = cp
    ranges.append((lo, hi))
    return ranges


def write_marks(rows: list[tuple[int, int]]) -> None:
    # magic U46K (marK), ver=1, nrow, rows(8B: lo/hi u32)
    buf = bytearray(b"U46K")
    buf += struct.pack("<HI", 1, len(rows))
    for lo, hi in rows:
        buf += struct.pack("<II", lo, hi)
    (OUT / "marks.bin").write_bytes(buf)
    print(f"marks.bin: {len(rows)} ranges, {len(buf)} bytes")


def write_meta() -> None:
    (OUT / "README.md").write_text(
        "# Generated tables (Unicode 15.1.0)\n\n"
        "Produced by `scripts/gen_uts46_tables.py`. Do not hand-edit binaries.\n"
        "Re-run the generator after updating files under `data/`.\n\n"
        "| Binary | Source |\n"
        "| --- | --- |\n"
        "| `uts46_map.bin` | `IdnaMappingTable.txt` |\n"
        "| `nfc.bin` | `UnicodeData.txt` + `CompositionExclusions.txt` |\n"
        "| `bidi.bin` | `DerivedBidiClass.txt` |\n"
        "| `joining.bin` | `DerivedJoiningType.txt` |\n"
        "| `marks.bin` | `UnicodeData.txt` GC Mn/Mc/Me (V5) |\n\n"
        "CCC for NFC / CheckJoiners Virama comes from `UnicodeData` field 3 "
        "(no separate DerivedCombiningClass table). V5 uses `marks.bin` "
        "(General_Category=Mark), not CCC≠0.\n",
        encoding="utf-8",
    )


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    rows, payload = load_mapping()
    write_mapping(rows, payload)
    write_bidi(load_bidi())
    write_joining(load_joining())
    write_marks(load_marks())
    ccc, decomp, comp = load_unicode_data()
    write_nfc(ccc, decomp, comp)
    write_meta()


if __name__ == "__main__":
    main()

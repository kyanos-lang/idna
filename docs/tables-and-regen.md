# Tables and regeneration

## Goal

Understand embedded Unicode **15.1.0** tables and how to regenerate them.

## Invariants

| Invariant | Meaning |
| :--- | :--- |
| Embed | Tables load at compile time via `std::embed::file` |
| Source | Upstream files under `data/`; binaries under `src/generated/` |
| Pin | Package `unicode_version()` returns `"15.1.0"` |

## Binaries

| Binary | Source |
| :--- | :--- |
| `uts46_map.bin` | `IdnaMappingTable.txt` |
| `nfc.bin` | `UnicodeData.txt` + `CompositionExclusions.txt` (+ Hangul algorithm) |
| `bidi.bin` | `DerivedBidiClass.txt` |
| `joining.bin` | `DerivedJoiningType.txt` |
| `marks.bin` | `UnicodeData.txt` GC Mn/Mc/Me (V5) |

Notes under `src/generated/README.md`.

## Regenerate

```bash
python3 scripts/gen_uts46_tables.py
```

Then rebuild smoke:

```bash
./scripts/build_smoke.sh
```

## Pitfalls

- Hand-editing `.bin` files — always regenerate from `data/`.
- Mixing Unicode versions across map / bidi / joining tables.
- Forgetting to re-run IdnaTestV2 after a Unicode bump.

## Related

- [Reference](reference.md) · [Overview](overview.md)

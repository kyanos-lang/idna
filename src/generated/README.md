# Generated tables (Unicode 15.1.0)

Produced by `scripts/gen_uts46_tables.py`. Do not hand-edit binaries.
Re-run the generator after updating files under `data/`.

| Binary | Source |
| --- | --- |
| `uts46_map.bin` | `IdnaMappingTable.txt` |
| `nfc.bin` | `UnicodeData.txt` + `CompositionExclusions.txt` |
| `bidi.bin` | `DerivedBidiClass.txt` |
| `joining.bin` | `DerivedJoiningType.txt` |
| `marks.bin` | `UnicodeData.txt` GC Mn/Mc/Me (V5) |

CCC for NFC / CheckJoiners Virama comes from `UnicodeData` field 3 (no separate DerivedCombiningClass table). V5 uses `marks.bin` (General_Category=Mark), not CCC≠0.

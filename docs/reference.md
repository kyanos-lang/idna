# Reference cheat sheet

## Package

| Field | Value |
| :--- | :--- |
| Import name | `idna` |
| Source | [github.com/kyanos-lang/idna](https://github.com/kyanos-lang/idna) |
| Version | **0.2.1** (`version()`) |
| Toolchain | **Kyanos 1.0.105** |
| Unicode | **15.1.0** (`unicode_version()`) |
| Entry | `src/lib.kya` |

## Public exports

| Area | Symbols |
| :--- | :--- |
| Processing | `to_ascii`, `to_ascii_opts`, `to_unicode`, `to_unicode_opts`, `IdnaOptions`, `options_default` |
| Errors | `IdnaError`, `describe`, `err_*`, `ERR_*` |
| Modules | `error`, `punycode`, `mapping`, `nfc`, `bidi`, `joining`, `process` |
| Meta | `version`, `unicode_version` |

## Smoke

| Path | Role |
| :--- | :--- |
| `scripts/build_smoke.sh` | Curated + IdnaTestV2 gates |
| Success markers | `idna_smoke_ok`, `idna_uts46_ok` |

## Related docs in this tree

[Index](index.md) · [Overview](overview.md) · [Getting started](getting-started.md) ·
[Processing](processing.md) · [Options and validity](options-and-validity.md) ·
[Errors](errors.md) · [Tables and regeneration](tables-and-regen.md)

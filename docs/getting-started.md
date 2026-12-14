# Getting started

## Goal

Depend on the package, convert a Unicode domain to ASCII, and run smoke.

## Invariants

| Invariant | Meaning |
| :--- | :--- |
| Pin | Package **0.2.0** expects toolchain **Kyanos 1.0.105** |
| Import | `mod idna;` — not `std::net::idna` |
| Defaults | `to_ascii` / `to_unicode` use `options_default()` (all checks on; transitional off) |

## Dependency

```toml
[dependencies.idna]
path = "../../../kpkgs/idna"
# or SDK/registry: share/pkgs/idna/<ver>/ when vendored
```

## First conversion

```kya
mod idna;
import idna::to_ascii;
import idna::to_unicode;
import idna::to_ascii_opts;
import idna::options_default;

fn main() {
    match to_ascii("münchen.de") {
        Ok(a) => { /* xn--mnchen-3ya.de */ }
        Err(e) => { /* e.code, e.message */ }
    };
    let mut opts = options_default();
    opts.transitional = true;
    match to_ascii_opts("faß.de", &opts) {
        Ok(a) => { /* fass.de */ }
        Err(_) => {}
    };
}
```

## Smoke / conformance

```bash
./scripts/build_smoke.sh
# curated → idna_smoke_ok
# IdnaTestV2 (Unicode 15.1.0) → idna_uts46_ok
```

## Pitfalls

- Importing tip `std::net::idna` and expecting full Validity — wrong fence.
- Assuming transitional processing is on by default — it is **off**.
- Editing generated binaries by hand — regenerate via scripts (see [Tables](tables-and-regen.md)).

## Related

- [Processing](processing.md) · [Errors](errors.md) · [Reference](reference.md)

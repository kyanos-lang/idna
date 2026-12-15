# idna

Pure-Kya **UTS #46** IDNA package. Independent of tip `std::net::idna` (punycode
+ bounded mapping floor for Boot / `prepare_name` / `auth_host`). Prefer tip for
the OS DNS / URL floor; use this package for full table-driven Processing.
**No Public Suffix List** (follow-on).

| | |
|---|---|
| Package | **`idna` 0.2.1** |
| Requires Kyanos | **1.0.105** |
| Unicode tables | **15.1.0** |
| Docs | [docs/index.md](docs/index.md) |

## Documentation

Field notes: [docs/index.md](docs/index.md) — fence vs tip,
Processing, options/Validity, errors, and table regeneration.

## Usage

```toml
[dependencies.idna]
version = "0.2.1"
```

```bash
kyanos pkg add idna@0.2.1
```

```kya
mod idna;
import idna::to_ascii;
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

## Smoke

```bash
./scripts/build_smoke.sh
# curated → idna_smoke_ok
# IdnaTestV2 (Unicode 15.1.0) → idna_uts46_ok
```

Catalogue: [Packages](https://kyanoslang.org/packages).

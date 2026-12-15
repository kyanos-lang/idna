# frontmatter

**Markdown frontmatter fence** codec for Kyanos: split `---` (YAML)
/ `+++` (TOML), optionally parse into `metadata::MetaMap`. Pure Kyanos. Not a
property-bag package — bags live in [`metadata`](../metadata/README.md).

| | |
|---|---|
| Package | **`frontmatter` 0.1.0** |
| Requires Kyanos | **1.0.105** |
| Depends | **`metadata`** |
| Docs | [docs/index.md](docs/index.md) |

## Documentation

Field notes: [docs/index.md](docs/index.md) — fence split,
`parse_document`, and errors.

## Usage

```toml
[dependencies.frontmatter]
path = "../../../kpkgs/frontmatter"
```

```kya
mod frontmatter;
import frontmatter::split;
import frontmatter::parse_document;

let s = split("---\ntitle: Ada\n---\n# Hi\n")?;
let doc = parse_document("---\ntitle: Ada\n---\nbody\n")?;
```

Does **not** own product key schemas, replace `std::markdown` render, or
scraper HTML meta.

## Smoke

```bash
export KYANOS_LIB=/path/to/kyanos/lib
./scripts/build_smoke.sh
# → frontmatter_smoke_ok
```

Catalogue: [Packages](https://kyanoslang.org/packages).

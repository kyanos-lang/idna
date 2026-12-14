# Overview and fence

## Goal

Choose this package when tip `std::net::idna` is not enough: you need full
UTS #46 Processing (Map → NFC → Break → Convert/Validate) plus Validity checks.

## Invariants

| Invariant | Meaning |
| :--- | :--- |
| Dual-home | Tip keeps the OS DNS / URL **floor**; this package is the **fat** Processing path |
| Specs | UTS #46, RFC 3492 (Punycode), RFC 5893 (Bidi), RFC 5892 ContextJ (Joiners) |
| Typed errors | Every fallible call returns `Result<T, IdnaError>` |
| No PSL | Public Suffix List is out of scope (follow-on); tip floor unchanged |
| Unicode pin | Embedded tables are Unicode **15.1.0** |

## Topology

```text
HTTP URL / DNS Boot / prepare_name / auth_host
        |
        +-- tip std::net::idna  (punycode + bounded mapping floor)
        |
Application needing full UTS #46
        |
        +-- kpkgs/idna  (this package) --> Map / NFC / Validity / ToASCII|ToUnicode
```

## Fence vs tip std

| Surface | Where |
| :--- | :--- |
| Punycode + bounded mapping floor | tip `std::net::idna` |
| Full UTS #46 Processing + Validity + IdnaTestV2 | **this package (0.2.0)** |
| Public Suffix List | out of scope (follow-on) |
| Fat DNS wire / EDNS / DoH | `kpkgs/dns` (separate fence) |

## When to use

- Accepting or normalising Unicode domain labels with full Validity (Bidi, joiners, STD3, length).
- Conformance against IdnaTestV2 / transitional vs nontransitional behaviour.
- Embedding table-driven Processing in a native service that already depends on packages.

## When not to use

- Boot SSRF / `auth_host` / DNS `prepare_name` floor → stay on tip `std::net::idna`.
- Need PSL / eTLD+1 → not available here yet.
- Expecting tip std to re-export this package — it will not (**KYANOS-595**).

## Related

- [Getting started](getting-started.md) · [Processing](processing.md) · [Options and validity](options-and-validity.md)

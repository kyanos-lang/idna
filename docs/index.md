# idna — UTS #46 for Kyanos

Package source of truth for integrating **`idna`** (**0.2.1**): pure-Kya
**UTS #46** Processing and Validity over Unicode **15.1.0** tables.

Aimed at Kyanos **developers**, **programmers**, and **architects** who need
full table-driven IDNA beyond the tip DNS / URL floor.

This package is **independent of** tip `std::net::idna` (punycode + bounded
mapping floor for Boot / `prepare_name` / `auth_host`). Prefer tip for the OS
DNS and HTTP URL floor; use **this package** for full Processing. Requires
toolchain **Kyanos 1.0.105**. **No Public Suffix List** (deferred).

## What you will be able to do

- Run UTS #46 **ToASCII** / **ToUnicode** with default or custom options.
- Toggle transitional processing, STD3 ASCII rules, hyphens, Bidi, joiners, DNS length.
- Map failures to typed `IdnaError` codes (`Result<T, IdnaError>` on every fallible call).
- Regenerate embedded Unicode tables from upstream data when bumping Unicode.

## Contents

- [Overview and fence](overview.md)
- [Getting started](getting-started.md)
- [Processing (ToASCII / ToUnicode)](processing.md)
- [Options and validity](options-and-validity.md)
- [Errors](errors.md)
- [Tables and regeneration](tables-and-regen.md)
- [Reference cheat sheet](reference.md)

## Related reading

| Need | Go here |
| :--- | :--- |
| Package stub / pins | [../readme.md](../readme.md) |
| Tip IDNA floor | Toolchain `std::net::idna` / [DNS](https://kyanoslang.org/docs/std/dns.html) / [standards](https://kyanoslang.org/docs/std/standards.html) |
| DNS wire codec | Sibling package [`dns`](https://github.com/kyanos-lang/dns) |
| Registry catalogue | [Packages](https://kyanoslang.org/packages) |

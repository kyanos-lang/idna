# Errors

## Goal

Interpret `IdnaError` codes and messages from Processing / Validity failures.

## Invariants

| Invariant | Meaning |
| :--- | :--- |
| Shape | `IdnaError { code: i32, message: string }` |
| Result | Fallible APIs return `Result<T, IdnaError>` |
| Describe | `describe(&e)` → `idna:<kind>` style summary |

## Codes

| Constant | Value | Meaning |
| :--- | ---: | :--- |
| `ERR_DISALLOWED` | 1 | Invalid / disallowed code point or label form |
| `ERR_VALIDITY` | 2 | CheckHyphens / validity criteria failure |
| `ERR_BIDI` | 3 | CheckBidi failure (RFC 5893) |
| `ERR_PUNYCODE` | 4 | Punycode encode/decode failure |
| `ERR_ARG` | 5 | Caller argument / empty label / bad UTF-8 / length arg |
| `ERR_INTERNAL` | 6 | Internal table / NFC failure |

Helpers: `err_disallowed`, `err_validity`, `err_bidi`, `err_punycode`, `err_arg`, `err_internal`.

## Pitfalls

- Matching only on `message` text — prefer `code` constants.
- Treating tip `SimpleError` from `std::net::idna` as interchangeable with `IdnaError`.
- Ignoring `ERR_INTERNAL` after a bad table regen or missing embed.

## Related

- [Getting started](getting-started.md) · [Tables and regeneration](tables-and-regen.md)

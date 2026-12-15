# Processing (ToASCII / ToUnicode)

## Goal

Run UTS #46 Processing end-to-end: Map → NFC → Break → Convert/Validate, then
emit ASCII (`xn--…`) or Unicode form.

## Invariants

| Invariant | Meaning |
| :--- | :--- |
| Pipeline | Map → NFC → Break → Convert/Validate |
| Entry points | `to_ascii` / `to_ascii_opts`, `to_unicode` / `to_unicode_opts` |
| Defaults | Non-`_opts` forms use `options_default()` |
| Punycode | RFC 3492 encode/decode on ACE labels |

## How to

```kya
import idna::to_ascii;
import idna::to_unicode;
import idna::to_ascii_opts;
import idna::to_unicode_opts;
import idna::options_default;

let ascii = to_ascii("münchen.de")?;
let uni = to_unicode(ascii.as_str())?;

let mut opts = options_default();
opts.transitional = true;
let t = to_ascii_opts("faß.de", &opts)?;
```

| API | Role |
| :--- | :--- |
| `to_ascii` | Processing + ToASCII with defaults |
| `to_ascii_opts` | Same with caller `IdnaOptions` |
| `to_unicode` | Processing + ToUnicode with defaults |
| `to_unicode_opts` | Same with caller options |

Modules under the hood: `mapping`, `nfc`, `punycode`, `bidi`, `joining`, `process`.

## Spec contract

| Spec | Role |
| :--- | :--- |
| **UTS #46** | Processing + ToASCII/ToUnicode; transitional vs nontransitional |
| **RFC 3492** | Punycode encode/decode |
| **RFC 5893** | CheckBidi / Validity V8 |
| **RFC 5892** ContextJ | CheckJoiners via Unicode Joining_Type |

## Pitfalls

- Feeding already-broken UTF-8 — decode failures surface as `ERR_ARG`.
- Mixing tip floor output assumptions with package Validity (stricter by default).
- Expecting PSL trimming of registrable domains — not implemented.

## Related

- [Options and validity](options-and-validity.md) · [Errors](errors.md)

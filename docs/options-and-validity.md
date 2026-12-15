# Options and validity

## Goal

Configure UTS #46 Validity checks and transitional processing deliberately.

## Invariants

| Invariant | Meaning |
| :--- | :--- |
| Struct | `IdnaOptions { check_hyphens, check_bidi, check_joiners, use_std3, verify_dns_length, transitional }` |
| Default | `options_default()` enables **all** checks; `transitional = false` |
| Opt-out | Disable individual checks only when you accept the corresponding risk |

## Validity checklist (UTS #46 §4.1)

| Check | Default | Option field |
| :--- | :--- | :--- |
| V1 NFC | yes (Map+NFC path; ACE decode checked) | (pipeline) |
| V2/V3 CheckHyphens | on | `check_hyphens` |
| V5 no leading Mark | on | (always in Validity path) |
| V6/V7 status + CheckJoiners | on | `check_joiners` |
| V8 CheckBidi | on | `check_bidi` |
| UseSTD3ASCIIRules | on | `use_std3` (post-NFC ASCII LDH) |
| VerifyDnsLength | on | `verify_dns_length` |
| Transitional_Processing | **off** | `transitional` |

## How to

```kya
import idna::options_default;
import idna::to_ascii_opts;

let mut opts = options_default();
opts.transitional = true;       // e.g. faß.de → fass.de
opts.verify_dns_length = false; // only if you knowingly skip length
let a = to_ascii_opts(host, &opts)?;
```

## Pitfalls

- Turning off `check_bidi` / `check_joiners` for “convenience” on untrusted input.
- Assuming transitional matches nontransitional results (ß / sharpness cases differ).
- Disabling `use_std3` without understanding LDH / forbidden ASCII.

## Related

- [Processing](processing.md) · [Errors](errors.md)

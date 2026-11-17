---
name: Bug report
about: A reproducible defect (wrong result, crash, invalid state accepted, failed replay)
title: "[bug] "
labels: bug
---

## Summary

<!-- One sentence: what is wrong? -->

## Input that reproduces it

<!-- Exact cube state (cp/co/ep/eo or facelet string) or scramble text, plus seed if random. -->

```text

```

## Steps to reproduce

1. <!-- step -->

## Expected behaviour

<!-- Per which document? (e.g. docs/04 V3, docs/05 Phase 2 move set) -->

## Actual behaviour

<!-- Exact output, error message, or failed replay result. Paste, do not paraphrase. -->

```text

```

## Environment

- Commit SHA:
- OS:
- Language runtime and version:
- Table checksums (if tables involved):

## Severity

- [ ] Wrong solution / failed replay (critical)
- [ ] Illegal state accepted or legal state rejected
- [ ] Crash or hang
- [ ] Performance regression
- [ ] Other

## Notes

<!-- Suspected cause, related issues. The fix must add this input to tests/regression/. -->

# Source Renderer Integrity

## Defect corrected

v0.9.1 applied interface palette substitutions inside the embedded Mozilla PDF.js bundle. That changed renderer constants used for default page ink and contrast behavior.

## v0.9.2 control

The PDF.js worker and runtime are restored byte-for-byte from the accepted v0.8.3 baseline.

| Component | SHA-256 | Baseline match |
|---|---|---:|
| PDF.js worker | `38cde5311957b86bc3669f93e7d2566de333a90055ed6635bef60d9bf00e96f2` | PASS |
| PDF.js runtime | `978fd1b2d134a98e98966186a97777bebf87d8e770dadab1ece3687e21a5aa6c` | PASS |

## Separation rule

```text
Product CSS and SVG identity
→ August palette

Vendored PDF renderer
→ untouched upstream constants
```

Results:

- PDF default ink literals: `#000000` × 13
- August palette constants inside vendor scripts: 0
- UI colors outside scripts: only `#B73F74`, `#443B35`, `#FDC57E`, `#00939B`

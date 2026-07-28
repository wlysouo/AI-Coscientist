# LaTeX Paper (Conference Style)

## Files

| File | Description |
|------|-------------|
| `main.tex` | English two-column paper |
| `main_zh.tex` | **Chinese** two-column paper (`ctexart`) |
| `references.bib` | Shared BibTeX bibliography |

## Compile (English)

```bash
cd docs/latex
pdflatex main
bibtex main
pdflatex main
pdflatex main
```

## Compile (Chinese, recommended XeLaTeX)

```bash
cd docs/latex
xelatex main_zh
bibtex main_zh
xelatex main_zh
xelatex main_zh
```

Overleaf: set compiler to **XeLaTeX**, main document `main_zh.tex`.

## Notes

- English draft uses `article` + two-column geometry.
- Chinese draft uses `ctexart` (`fontset=windows`; on Linux/macOS try `fontset=fandol` or `fontset=mac`).
- Citations use `natbib` numeric style (`plainnat`) and shared `references.bib`.
- Replace the anonymous author block before submission.

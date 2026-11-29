# Changelog

All notable changes to NJU-Beamer are documented in this file.

## v0.2.0 - 2026-11-29

- Ten new theme entries adapted from the official Nanjing University PPT templates, all sharing `beamerthemeNJUBase.sty` and the same public interface:
  - 120th-anniversary series: `nju-120-zhu`, `nju-120-zi`, `nju-120-hai`, `nju-120-tian`, `nju-120-qing`, `nju-120-teng`.
  - 2024 奋进 series: `nju-2024-red`, `nju-2024-green`, `nju-2024-blue`, `nju-2024-yellow`.
- Ten matching templates in `templates/`; `make build` now compiles fourteen decks.
- Decoration assets extracted from the source presentations under `shared-assets/pptx/` with reproducible scripts (`scripts/extract-pptx-120.py`, `scripts/extract-pptx-2024.py`) and SHA-256 manifests in `assets-src/`.
- Text remains native Beamer/LaTeX in every theme; the source PPTX files are local inputs and are not redistributed.

## v0.1.0 - 2026-11-11

- Four theme entries on one shared implementation: `nju` (campus background), `nju-plain`, `nju-report` and `nju-showcase` (gradient cover, navigational section pages, progress footline).
- Nanjing University purple palette (`#5C0F56`, CMYK 50/100/0/40) with a gold accent.
- Vector runtime assets generated from `assets-src/nju-assets.tex`: emblem, name lockup, motto, North Building skyline, ribbon background and the slide background.
- Shared components: `njuquote*` callouts, `\NJUstat`, `\NJUmark`, `\NJUchip`, `\NJUsteps`, `\NJUmeter`, `Code`, `Figure`, `Table`.
- Practice deck `Midterm-Defense-LiAnode` in the `nju` and `nju-showcase` styles.

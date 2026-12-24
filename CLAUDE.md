# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Build Commands

```bash
./build.sh all           # general, architect, payment, academic-id, academic-en PDFs + index.html + card.html
./build.sh artivisi      # general profile, artivisi template → output/cv-endy-YYYYMMDD.pdf
./build.sh architect     # → output/cv-endy-YYYYMMDD-architect.pdf
./build.sh payment       # → output/cv-endy-YYYYMMDD-payment.pdf
./build.sh academic-id   # academic CV, Indonesian
./build.sh academic-en   # academic CV, English
./build.sh html          # GitHub Pages version → index.html
./build.sh card          # digital business card → card.html
./build.sh moderncv|awesome-cv|altacv|jakes   # alternative templates, general profile
```

Requires Docker. The target argument is mandatory.

## Architecture

One fact base, several profiles:

```
src/cv.yaml → src/build-data.py <profile> → output/cv-data.yaml → Pandoc + template → .tex → LaTeX → PDF
```

- `src/cv.yaml` is the only place to edit content. Do not recreate per-CV data files.
- Sections (`experience`, `software_development`, `consulting`, `training_topics`, `opensource`, `writings`, `education`, `publications`, `teaching`, `community_service`, `speaking`) list entries with an `id`.
- `profiles.<name>.sections.<section>` lists the ids a profile shows, in display order. Inclusion and order live there, not on the entry.
- An entry's top-level fields apply to all profiles; `variants.<profile>` adds or replaces fields for one profile.
- `src/build-data.py` has no defaults: unknown id, missing required field (see `REQUIRED`), or an entry shown by no profile is an error.
- Academic profiles carry `labels` (section titles) so `src/templates/academic/template.tex` serves both languages.

## Content rules

- Commercial profiles (general, architect, payment): no academic degrees after the name. Academic profiles: `personal.suffix` carries them.
- Client confidentiality is per client. PT Kereta Api Indonesia: name only, no architecture or technology. The 2026 back-office entry in the payment profile must not identify the institution or the network.
- The general and payment CVs are kept to two pages; check the page count after adding entries.

## Template System

Templates use Pandoc variable syntax (`$variable$`, `$for(list)$...$endfor$`, `$if(condition)$...$endif$`).

- `artivisi`, `academic`, `moderncv`, `jakes`: pdflatex
- `awesome-cv`: xelatex
- `altacv`: lualatex

Custom `.cls` files (altacv.cls, awesome-cv.cls) are copied to output/ before compilation and removed afterwards.

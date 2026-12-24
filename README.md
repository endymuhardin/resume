# Resume - Endy Muhardin

Data-driven CV: one YAML fact base, several profiles, LaTeX/HTML templates rendered with Pandoc.

## Build

```bash
./build.sh all           # the five CVs below, plus index.html and card.html

./build.sh artivisi      # general CV                     → output/cv-endy-YYYYMMDD.pdf
./build.sh architect     # solution architect CV          → output/cv-endy-YYYYMMDD-architect.pdf
./build.sh payment       # payment systems CV             → output/cv-endy-YYYYMMDD-payment.pdf
./build.sh academic-id   # academic CV, Indonesian        → output/cv-endy-YYYYMMDD-academic-id.pdf
./build.sh academic-en   # academic CV, English           → output/cv-endy-YYYYMMDD-academic-en.pdf
./build.sh html          # GitHub Pages version           → index.html
./build.sh card          # digital business card          → card.html

./build.sh moderncv      # alternative templates for the general profile
./build.sh awesome-cv
./build.sh altacv
./build.sh jakes
```

Requires Docker. The target is mandatory.

## How it works

```
src/cv.yaml ──build-data.py <profile>──▶ output/cv-data.yaml ──pandoc + template──▶ .tex ──LaTeX──▶ PDF
```

- `src/cv.yaml` holds every fact once.
- A top-level section (`experience`, `software_development`, `publications`, ...) lists entries, each with an `id`.
- `profiles.<name>` holds what differs per CV: title, summary, skills, and `sections.<section>`, the list of entry ids that profile shows, in display order.
- An entry's own fields apply to every profile. `variants.<profile>` adds or replaces fields for that profile (different wording, or another language).
- `src/build-data.py` stops with an error on an unknown id, a missing required field, or an entry that no profile shows.

| Profile | Template | Pages |
|---|---|---|
| `general` | `src/templates/artivisi` (also html, card, and the alternative templates) | 2 |
| `architect` | `src/templates/artivisi` | 3 |
| `payment` | `src/templates/artivisi` | 2 |
| `academic-id`, `academic-en` | `src/templates/academic` | 3–4 |

## Editing

- New fact: add one entry to its section in `src/cv.yaml`, then add its id to `sections` of every profile that should show it.
- Different wording for one profile: add the field under `variants.<profile>` of that entry.
- Remove an entry from one CV: delete its id from that profile's `sections`.
- After a change, set `style.last_update` and run `./build.sh all`.

## GitHub Pages

`index.html` is served at `https://endymuhardin.github.io/resume/`.

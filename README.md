# SEAA Authors Atlas

**Open the atlas: https://atlas-science.github.io/SEAA_atlas/**

A map of the people of **SEAA (the Euromicro Conference on Software Engineering and Advanced Applications)**
and of the general **EUROMICRO Conference** it grew out of. EUROMICRO met every year since 1975 on
microprocessors, computer architecture and software; since 2005 the conference is called SEAA and is about
software engineering. SEAA counts its editions on from EUROMICRO (EUROMICRO 1975 = 1st, SEAA 2026 = 52nd).
Since 2002 it is held together with **DSD**, the Euromicro conference on digital system design (same place,
same days); DSD has its own atlas: https://github.com/ATLAS-science/DSD_atlas.

- Every circle is a person who wrote a paper at SEAA or EUROMICRO.
- A line joins two people who wrote a paper together. A thicker line means more joint papers.
- People linked by a chain of co-authors (a co-author of a co-author, and so on) form a *group*.
  The colours show the largest groups.

Click a circle to see the person's SEAA papers and co-authors.
Type a name or a word of a title in the search box.

## What is inside

The atlas has the papers of 32 conferences: EUROMICRO 1994 (20th, Liverpool), EUROMICRO 1996-2004 and
SEAA 2005-2026 (52nd, Kraków). EUROMICRO 1975-1993 and 1995 are named in the list of conferences, but their
papers are not in the atlas yet: they were printed in books and in the journal "Microprocessing and
Microprogramming" and are in no open database of conference papers.
In 1998-2000 the "Digital Systems Design" part of the EUROMICRO Conference (volume 1 of its proceedings,
except the 1998 workshop on dependable computing systems) is in the DSD atlas, as the first three DSD conferences.
The exact numbers of the current build are in [`data/stats.json`](data/stats.json).

## Where the data come from

- **Papers and authors**: from **dblp**, the computer science bibliography (https://dblp.org/db/conf/euromicro/):
  every paper of the proceedings with its authors, read from the dblp XML dump (https://dblp.org/xml/).
  `tools/import_dblp.py` turns it into one text file per year in [`data/programs/`](data/programs/).
  Keynotes and invited talks are marked as such and counted apart from the papers. In 2003 the proceedings
  print an introduction by the chair of most sessions: these are shown as the sessions with their chairs.
- **Completeness check**: every year was compared once with OpenAlex (https://openalex.org/) and Crossref
  (https://www.crossref.org/), the records of the IEEE and Springer proceedings. dblp lacks three whole sets,
  which come from the OpenAlex records of their proceedings: **EUROMICRO 1994** (88 papers), the volume of
  **short contributions of EUROMICRO 1997** (44 papers), and **SEAA 2008** (58 papers, a keynote and a panel).
  Three more papers of 1999-2000 and a keynote of SEAA 2012 were added too. The other differences are front
  matter (covers, prefaces, committees, messages of the chairs).
  A person of these added papers is joined to a dblp person when the person's ORCID is on their dblp records,
  or exactly one DSD/SEAA author of the years around it has the same name, or exactly one dblp person has the
  same full name. The others are shown by name only.
- **Dates and places** of the conferences: the dblp records of the proceedings, and the Euromicro list of past
  conferences (https://euromicro.org/cms/index.php/events-and-conferences/history) for the years dblp lacks.
  They are in [`data/workshops.yaml`](data/workshops.yaml).

## How a person is found

dblp gives every author an id of their own and keeps people with the same name apart
("Gang Li 0001", "Gang Li 0015"). The atlas follows dblp exactly: one dblp person is one circle,
and the circle links to the person's dblp page. If dblp is wrong (one person split in two, or two
people joined), the fix is a line in [`data/people.yaml`](data/people.yaml). Even better, tell dblp,
so that every user of dblp gets the fix.

## Not in yet

- The papers of EUROMICRO 1975-1993 and 1995.
- Sessions and session chairs (the proceedings list the papers only), except 2003.
- The workshops held with DSD and SEAA.
- Affiliations.

The **Work in Progress (WiP) session** that DSD and SEAA hold together (short talks and posters on research
that has not reached its final results yet, published in a separate WiP volume, since 2023 in the WiPiEC
Journal) has an atlas of its own, kept with the DSD atlas: **https://atlas-science.github.io/DSD_atlas/wip/**
(data in https://github.com/ATLAS-science/DSD_atlas/tree/main/wip/data). In the combined atlas of all
conferences its galaxy lies between the DSD and the SEAA galaxies.

## One of several conference atlases

This atlas is built with the same tools and the same data format as the other conference atlases
(for example the [IWLS Authors Atlas](https://github.com/ATLAS-science/IWLS_ATLAS)). Every build also writes
[`docs/exchange.json`](docs/exchange.json) in the shared format described in
[`CONFERENCE-ATLAS.md`](CONFERENCE-ATLAS.md), so that a combined atlas can follow one person
across conferences.

## Files

| File | What it is |
|---|---|
| `data/atlas.yaml` | settings of this atlas: name, links, texts of the page |
| `data/programs/seaa<year>.txt` | the papers of one conference ([format](data/programs/README.md)) |
| `data/workshops.yaml` | number, year, dates and place of every SEAA and EUROMICRO Conference |
| `data/people.yaml` | fixes to dblp, and the dblp id of every person |
| `data/authors.csv` | one line per person: name, papers, co-authors, group |
| `data/papers.csv` | one line per paper |
| `data/layout.json` | positions of the circles (kept between builds) |
| `docs/index.html`, `docs/atlas.js` | the web page (served by GitHub Pages) |
| `docs/exchange.json` | all data in the shared format of the conference atlases |
| `tools/` | the scripts below |

## Building it again

```
pip install -r requirements.txt
python3 tools/import_dblp.py dblp-dsd-seaa.tsv extra-dsd.tsv extra-seaa.tsv 1994 1996 ... 2026   # the papers
python3 tools/check_atlas.py           # are the data files correct?
python3 tools/build_atlas.py           # build docs/atlas.js, docs/exchange.json, data/*.csv, data/stats.json
python3 tools/build_atlas.py --layout  # the same, with new positions for everyone
```

The page uses [vis-network](https://visjs.github.io/vis-network/) for the drawing.

## Visit counter

The page counts visits with [GoatCounter](https://www.goatcounter.com/). It sets no cookies and
stores no personal data: only the page, the site a visitor came from, the country, the browser
and the screen size.
To tell people from robots, it also notes, once per visit, what the visitor looks like: a person (moved about the page,
stayed for a minute, opened an author's card), a robot (its browser names a device that cannot exist) or no movement at
all. It never notes which author, nor what was typed.

"""Write the programme files of this atlas (DSD or SEAA) from dblp.

DSD (Euromicro Conference on Digital System Design) and SEAA (Euromicro Conference on Software
Engineering and Advanced Applications) are held together every year, by Euromicro. Both atlases use
this same tool; data/atlas.yaml (id: dsd or seaa) says which one is built.

The papers are not copied by hand: they come from dblp, which lists every paper of the proceedings
with its authors and gives every author a *dblp person id* ("pid"). Two people with the same name have
different pids (dblp prints them "Gang Li 0015", "Gang Li 0001"), so the pid tells people apart better
than the name.

Which dblp records belong to which conference:
- DSD 2001-2025: the records with crossref conf/dsd/<year> (https://dblp.org/db/conf/dsd/).
- DSD 1998-2000: DSD began as the "Digital Systems Design" part of the general EUROMICRO Conference;
  its papers are in volume 1 of the EUROMICRO proceedings (dblp conf/euromicro/<year>, first page
  printed 1xxx or 10xxx). In 1998 volume 1 also holds the workshop on dependable computing systems
  (pages 10372 and on): those papers stay with the EUROMICRO Conference.
- SEAA: every other record of conf/euromicro/ (https://dblp.org/db/conf/euromicro/). SEAA counts its
  editions on from the general EUROMICRO Conference (EUROMICRO 1996 = 22nd, SEAA 2002 = 28th), so the
  SEAA atlas has the EUROMICRO Conference before 2005 too. SEAA 2025 and 2026 are in three and two
  Springer volumes (conf/euromicro/2025, 2025-2, 2025-3, 2026-1, 2026-2).

Input: a text file with one line per dblp record, fields separated by a TAB:
    year, dblp key, dblp type, title, authors, pages, doi [, crossref]
where authors are "Name#pid" joined by ";". It is made from the dblp XML dump (https://dblp.org/xml/).

Run:  python3 tools/import_dblp.py dblp-dsd-seaa.tsv extra.tsv 1998 1999 ... 2026
It writes data/programs/<id><year>.txt for the years named, and the dblp ids of all people
at the end of data/people.yaml (after the line "# dblp ids, written by tools/import_dblp.py").

How a person is written in a programme file: "Gang Li {Gang Li Dblpgcxccffyfb}".
The page shows the name as dblp prints it, without the number ("Gang Li").
The part in braces is the person's id: the name plus the dblp pid written in letters
(digits 0-9 -> a-j, "/" -> x, "-" -> y). So every dblp person is exactly one circle:
two people with one name are never joined, and one person is never split.
Keynotes ("Keynote: ...", type "Keynote") are written as @keynote, and the invited talks of the
EUROMICRO Conferences of 1998-2000 (printed with no page numbers) as @invited: shown, but not counted
as papers. Records with no authors (front matter, the proceedings themselves) are left out.

More input files may follow the first one: rows of the same form for papers of the proceedings that
dblp lacks (found in the one-time completeness check against Crossref and OpenAlex; their key is
"doi:<doi>", and their crossref field is empty). The tool knows which conference such a file is for
from its name (extra-dsd.tsv, extra-seaa.tsv). There an author may have no dblp id ("Name#"): such a
person is written by name only.
"""
import collections
import html
import pathlib
import re
import sys

from atlas_lib import DATA, PROGRAMS, config, name_key, title_key

MARK = "# dblp ids, written by tools/import_dblp.py (do not edit by hand below this line)"
KEYNOTE = re.compile(r"^keynote\b", re.I)                       # "Keynote: ..."
PANEL = re.compile(r"\(panel[^)]*\)|^panel\b", re.I)            # "(panel session)", "Panel: ..." (none so far)
TUTORIAL = re.compile(r"^tutorial\b", re.I)                       # "Tutorial: ..."
SUFFIX = re.compile(r"\s+\d{4}$")          # dblp homonym number: "Gang Li 0015"
CONF = config()["id"]                      # "dsd" or "seaa"
SHORT = config()["short"]
SOURCE = {0: "https://dblp.org/db/conf/dsd/" if CONF == "dsd" else "https://dblp.org/db/conf/euromicro/"}
if CONF == "dsd":
    for y in (1998, 1999, 2000):
        SOURCE[y] = f"https://dblp.org/db/conf/euromicro/euromicro{y}.html (volume 1 of the EUROMICRO proceedings)"
# talks the dblp records do not mark: keynotes and invited talks printed without page numbers
# (read on the records: printed without page numbers, or on one page before the papers)
KEYNOTES = {"conf/euromicro/Lyu98", "conf/euromicro/Chiola98", "conf/euromicro/Claasen99",
            "conf/euromicro/Maurer00", "conf/euromicro/Patt00", "conf/euromicro/Man00",
            "conf/euromicro/Belli01", "conf/euromicro/Russell01", "conf/euromicro/Bulterman02",
            "conf/euromicro/Loesch03", "conf/euromicro/Succi03", "conf/euromicro/Berndt04"}
INVITED = {"conf/euromicro/Decina99", "conf/euromicro/Littlewood99", "conf/euromicro/Magnani99",
           "conf/euromicro/Sundberg99", "conf/euromicro/Turnbull99", "conf/euromicro/Schlebusch00",
           "conf/dsd/Ernst01", "conf/dsd/Guccione01", "conf/dsd/PerkowskiK01"}
# a session chair's introduction printed at the start of the session: written as "@session <title> | <chair>",
# so the papers after it (in the order of their pages) are that session's
SESSIONS = {"conf/euromicro/Crnkovic03a", "conf/euromicro/Grosspietsch03",
            "conf/euromicro/Grosspietsch03a", "conf/euromicro/Grunbacher03", "conf/euromicro/Hausheer03",
            "conf/euromicro/Jonge03", "conf/euromicro/Klockner03", "conf/euromicro/Mauthe03",
            "conf/euromicro/Roedig03", "conf/euromicro/Zink03", "conf/euromicro/Suenbuel03a"}
# messages and introductions of the chairs of a whole track or workshop (front matter)
FRONT = {"conf/dsd/Schoeberl22", "conf/euromicro/Demirors03", "conf/euromicro/ChroustH03", "conf/euromicro/Jozwiak99", "conf/euromicro/Howard99",
         "conf/euromicro/Grosspietsch00", "conf/euromicro/X01a"}


def conference_of(crossref, year, pages):
    """dsd or seaa: which conference a dblp record of conf/dsd/ or conf/euromicro/ belongs to."""
    if crossref.startswith("conf/dsd/"):
        return "dsd"
    if not crossref.startswith("conf/euromicro/"):
        return None
    m = re.match(r"\d+", pages or "")
    if year in (1998, 1999, 2000) and m and m.group().startswith("1") and not (year == 1998 and int(m.group()) >= 10372):
        return "dsd"     # volume 1 of the EUROMICRO proceedings: the Digital Systems Design part
    return "seaa"


def code(pid):
    out = []
    for c in pid.lower():
        if c.isdigit():
            out.append("abcdefghij"[int(c)])
        elif c.isalpha():
            out.append(c)
        elif c == "/":
            out.append("x")
        else:
            out.append("y")
    return "Dblp" + "".join(out)


def clean_title(t):
    t = html.unescape(t).strip().replace("|", "/")
    t = re.sub(r"\s+", " ", t)
    if t.endswith(".") and not t.endswith(".."):
        t = t[:-1]
    if t[:1] in "@#":
        t = "​" + t     # a title may not start like a command or a comment
    return t


def main():
    srcs = [pathlib.Path(a) for a in sys.argv[1:] if not a.isdigit()]
    years = {int(y) for y in sys.argv[1:] if y.isdigit()}
    rows = collections.defaultdict(list)
    skipped = collections.Counter()
    skipped_other = collections.Counter()
    pid_of = {}                                   # person id in the atlas -> dblp pid
    src_of = {}
    lines = []
    for s in srcs:
        for l in s.read_text(encoding="utf-8").splitlines():
            if l.strip():
                lines.append(l)
                src_of.setdefault(l, s.name)
    extra = collections.Counter()
    # one id per dblp person, even when papers print the name in two ways:
    # the id is made from the spelling used most often
    spellings = collections.defaultdict(collections.Counter)
    for line in lines:
        for a in html.unescape(line.split("\t")[4]).split(";"):
            if a:
                name, _, pid = a.rpartition("#")
                spellings[pid][SUFFIX.sub("", name).strip()] += 1
    main_name = {pid: sorted(c.items(), key=lambda x: (-x[1], x[0]))[0][0] for pid, c in spellings.items()}
    for line in lines:
        f = line.split("\t")
        if len(f) not in (7, 8):
            raise SystemExit(f"bad line: {line[:80]}")
        year, key, typ, title, authors, pages, doi = f[:7]
        crossref = f[7] if len(f) == 8 else ""
        year = int(year)
        if crossref.startswith("conf/euromicro/2025"):
            year = 2025
        if year not in years or typ == "Editorship":
            continue
        if key.startswith("doi:"):
            if f"extra-{CONF}" not in src_of[line]:
                continue                     # a fill-in for the other conference
        elif conference_of(crossref, year, pages) != CONF:
            skipped_other[crossref] += 1     # not the proceedings of this conference
            continue
        people = []
        for a in html.unescape(authors).split(";"):
            if not a:
                continue
            name, _, pid = a.rpartition("#")
            shown = SUFFIX.sub("", name).strip()
            if not pid:                       # not in dblp: the name as printed
                people.append(shown)
                continue
            full = f"{main_name[pid]} {code(pid)}"
            people.append(f"{shown} {{{full}}}")
            pid_of[name_key(full)] = pid
        if not people:
            skipped[year] += 1
            continue
        m = re.match(r"\d+", pages or "")
        if key.startswith("doi:"):
            extra[year] += 1
        rows[year].append((int(m.group()) if m else 10 ** 6, key, clean_title(title), people, doi, typ))
    for year in sorted(rows):
        only_extra = extra[year] == len(rows[year])
        lines = [f"# {SHORT} {year}"]
        if only_extra:
            lines += [f"# source: OpenAlex (https://api.openalex.org/) and Crossref (https://api.crossref.org/), read 2026-12-14:",
                      f"#   the papers of the proceedings of {SHORT} {year}, which dblp does not list",
                      "#   (dblp XML dump https://dblp.org/xml/ of 2026-12-04)",
                      "# A person is joined to a dblp person when the ORCID is on the person's dblp records, or exactly one",
                      "# DSD/SEAA author of the years around it fits, or exactly one dblp person has the full name;",
                      "# the others are written by name only. When dblp lists this year, this file is made again from dblp."]
        else:
            lines += [f"# source: {SOURCE.get(year, SOURCE[0])}",
                      "#   (dblp XML dump https://dblp.org/xml/ of 2026-12-04, read 2026-12-14)",
                      "# All papers of the proceedings as dblp lists them, in the order of their first pages."]
            if CONF == "dsd" and year in (1998, 1999, 2000):
                lines.append("# DSD was then the Digital Systems Design part of the EUROMICRO Conference: these are the papers of volume 1"
                             " of its proceedings" + (" (pages 10001-10371)." if year == 1998 else "."))
        lines += ["# GAP: no sessions or session chairs (the proceedings list the papers only), except where a chair's introduction is printed;"
                  " keynotes and invited talks are marked @keynote / @invited.",
                  f"# Left out: {skipped[year]} records with no authors."]
        if extra[year] and not only_extra:
            lines.insert(3, f"#   + {extra[year]} items of the proceedings that dblp lacks, from OpenAlex/Crossref (read 2026-12-14);"
                            " authors not in dblp are written by name only")
        seen, body = set(), []
        for art, key, title, people, doi, typ in sorted(rows[year]):
            tk = title_key(title)
            if tk in seen:     # dblp lists a few papers twice (two records, one paper)
                lines.append(f"# dblp lists this paper twice, kept once: {title}")
                continue
            seen.add(tk)
            if key in FRONT:
                lines.append(f"# left out (a message of the chairs, front matter): {title}")
                continue
            kind = ("@session " if key in SESSIONS else
                    "@invited " if typ == "Invited Talk" or key in INVITED else "@keynote " if typ == "Keynote" or key in KEYNOTES
                    else "@panel " if PANEL.search(title)
                    else "@keynote " if KEYNOTE.search(title) else "@talk " if TUTORIAL.search(title) else "")
            if kind == "@session ":   # "Introduction from the session chair - X" -> "X"
                title = re.sub(r"^introduction from (the )?session chair\s*-?\s*", "", title, flags=re.I).strip() or "Session"
            body.append(f"{kind}{title} | {'; '.join(people)}")
        lines += body
        (PROGRAMS / f"{CONF}{year}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(f"{CONF}{year}.txt: {len(body)} items")
    # dblp ids of every person in every programme file (old years too)
    path = DATA / "people.yaml"
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    head = text.split(MARK)[0].rstrip() + "\n\n"
    old = {}
    for m in re.finditer(r"- \{id: (name:[a-z0-9-]+), dblp: \"([^\"]+)\"\}", text.split(MARK)[1] if MARK in text else ""):
        old[m.group(1)] = m.group(2)
    old.update(pid_of)
    used = set()
    for p in PROGRAMS.glob(f"{CONF}*.txt"):
        for m in re.finditer(r"\{([^}]+)\}", p.read_text(encoding="utf-8")):
            used.add(name_key(m.group(1)))
    body = [f"  - {{id: {k}, dblp: \"{old[k]}\"}}" for k in sorted(used) if k in old]
    if "info:" not in head:
        head += "info:\n"
    path.write_text(head + MARK + "\n" + "\n".join(body) + "\n", encoding="utf-8")
    print(f"people.yaml: {len(body)} dblp ids")
    for c, n in sorted(skipped_other.items()):
        print(f"left out (not the {SHORT} proceedings): {c}: {n}")


if __name__ == "__main__":
    main()

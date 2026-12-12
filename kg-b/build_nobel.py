"""Build nobel.xlsx from Wikipedia.

Run: uv run --with pandas --with lxml --with openpyxl --with requests python build_nobel.py
"""
import re
import unicodedata
from datetime import date
from pathlib import Path

import lxml.html as L
import pandas as pd
import requests
from openpyxl import Workbook
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo

HERE = Path(__file__).parent
COUNTRIES_XLSX = HERE.parent / "kg-a" / "countries.xlsx"
OUT = HERE / "nobel.xlsx"
UA = {"User-Agent": "NobelTableBuilder/1.0 (educational script; python-requests)"}
URL_BY_COUNTRY = "https://en.wikipedia.org/wiki/List_of_Nobel_laureates_by_country"
URL_LAUREATES = "https://en.wikipedia.org/wiki/List_of_Nobel_laureates"
FIRST_YEAR = 2000
TODAY = date.today()

# Wikipedia name -> name used in countries.xlsx (Info sheet)
ALIASES = {
    "Russia/ USSR": "Russia",
    "Russia/USSR": "Russia",
    "Russia and Soviet Union": "Russia",
    "Czechia": "Czech Republic",
    "East Timor": "Timor-Leste",
    "China, People's Republic of": "China",
    "China, Republic of": "Taiwan",
    "Congo, Democratic Republic": "Democratic Republic of the Congo",
    "Myanmar (Burma)": "Myanmar",
}


def fetch(url):
    r = requests.get(url, headers=UA, timeout=60)
    r.raise_for_status()
    return L.fromstring(r.content)


def clean(s):
    s = re.sub(r"\[[^\]]*\]", "", s)  # footnote markers
    return re.sub(r"\s+", " ", s).strip()


def norm(s):
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z ]", "", s.lower()).strip()


def key_href(a):
    return a.get("href", "").split("/wiki/")[-1].split("#")[0]


def to_country(name, known, unmatched):
    name = ALIASES.get(name, name)
    if name not in known:
        unmatched.add(name)
        return None
    return name


known = set(pd.read_excel(COUNTRIES_XLSX, sheet_name="Info")["Country"].dropna())

# ---------- ByCountry: summary table ----------
doc_c = fetch(URL_BY_COUNTRY)
summary = next(t for t in doc_c.iter("table") if "Number of Nobel laureates" in t.text_content())
by_country, unmatched_summary = [], set()
for tr in summary.findall(".//tr"):
    tds = tr.findall("td")
    if len(tds) < 2:
        continue
    raw_country = clean(tds[0].text_content())
    raw_count = clean(tds[1].text_content())
    country = to_country(raw_country, known, unmatched_summary)
    if country is None:
        continue
    m = re.fullmatch(r"(\d+)(?: \(\d+\))?", raw_count)
    # Store an int when the source gives one number; otherwise keep the source text as-is.
    by_country.append({"Country": country, "Laureates": int(m.group(1)) if m else raw_count})
df_country = pd.DataFrame(by_country)

# ---------- per-country laureate lists (for the Country column) ----------
sec_h2 = doc_c.xpath('//h2[@id="Nobel_Prizes_by_category/country_of_birth"]')[0]
countries_of = {}  # lookup key -> set of countries
unmatched_sections = set()
for h3 in sec_h2.getparent().getparent().xpath(".//h3"):
    country = to_country(clean(h3.text_content()), known, unmatched_sections)
    if country is None:
        continue
    section = h3.getparent().getparent() if h3.getparent().tag == "div" else h3.getparent()
    for li in section.xpath(".//li"):
        links = li.xpath("./a[contains(@href,'/wiki/')]")
        ym = re.search(r"(\d{4})", li.text_content()[::-1][:40][::-1])
        if not links or not ym:
            continue
        year = int(ym.group(1))
        a = links[0]
        for k in (("href", key_href(a)), ("name", year, norm(a.text_content())),
                  ("surname", year, norm(a.text_content()).split(" ")[-1])):
            countries_of.setdefault(k, set()).add(country)

# ---------- Laureates 2000..today ----------
doc_l = fetch(URL_LAUREATES)
main = doc_l.xpath("//table")[0]
rows = main.findall(".//tr")
categories = [clean(th.text_content()).replace("Physiologyor", "Physiology or")
              for th in rows[0].findall("th")][1:]
laureates, no_country = [], []
for tr in rows[1:]:
    th = tr.find("th")
    if th is None or not clean(th.text_content()).isdigit():
        continue
    year = int(clean(th.text_content()))
    if year < FIRST_YEAR or year > TODAY.year:
        continue
    for cat, td in zip(categories, tr.findall("td")):
        for a in td.xpath(".//a[contains(@href,'/wiki/')]"):
            if a.getparent().tag == "sup" or "cite_note" in a.get("href", ""):
                continue
            name = clean(a.text_content())
            if not name:
                continue
            found = (countries_of.get(("href", key_href(a)))
                     or countries_of.get(("name", year, norm(name)))
                     or countries_of.get(("surname", year, norm(name).split(" ")[-1])))
            if not found:  # e.g. "Abiy Ahmed" vs "Abiy Ahmed Ali": same year, one name prefixes the other
                n = norm(name)
                hits = [v for k, v in countries_of.items() if k[0] == "name" and k[1] == year
                        and (k[2].startswith(n + " ") or n.startswith(k[2] + " "))]
                found = set().union(*hits) if len(hits) == 1 else None
            if not found:
                no_country.append(f"{year} {cat}: {name}")
            laureates.append({"Name": name, "Year": year, "Category": cat,
                              "Country": "; ".join(sorted(found)) if found else None})
df_laur = pd.DataFrame(laureates)

# ---------- ByCategory ----------
df_cat = (df_laur.groupby("Category", sort=False).size()
          .reindex(categories).reset_index(name="Count"))

# ---------- Sources ----------
retrieved = TODAY.isoformat()
df_src = pd.DataFrame([
    {"Sheet": "ByCountry", "URL": URL_BY_COUNTRY, "Retrieved": retrieved},
    {"Sheet": "Laureates", "URL": URL_LAUREATES + " ; " + URL_BY_COUNTRY, "Retrieved": retrieved},
    {"Sheet": "ByCategory", "URL": URL_LAUREATES, "Retrieved": retrieved},
])

# ---------- write workbook ----------
wb = Workbook()
wb.remove(wb.active)
for sheet, tbl, df in [("ByCountry", "tblByCountry", df_country),
                       ("Laureates", "tblLaureates", df_laur),
                       ("ByCategory", "tblByCategory", df_cat),
                       ("Sources", "tblSources", df_src)]:
    ws = wb.create_sheet(sheet)
    ws.append(list(df.columns))
    for row in df.itertuples(index=False):
        ws.append([None if pd.isna(v) else v for v in row])
    ref = f"A1:{get_column_letter(df.shape[1])}{len(df) + 1}"
    t = Table(displayName=tbl, ref=ref)
    t.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showRowStripes=True)
    ws.add_table(t)
    for i, col in enumerate(df.columns, 1):
        width = max([len(str(col))] + [len(str(v)) for v in df[col] if not pd.isna(v)])
        ws.column_dimensions[get_column_letter(i)].width = min(width + 2, 80)
    ws.freeze_panes = "A2"
wb.save(OUT)

print(f"Wrote {OUT}")
for name, df in [("ByCountry", df_country), ("Laureates", df_laur),
                 ("ByCategory", df_cat), ("Sources", df_src)]:
    print(f"  {name}: {len(df)} rows")
if unmatched_summary | unmatched_sections:
    print("Skipped (not in countries.xlsx):", sorted(unmatched_summary | unmatched_sections))
nonint = df_country[df_country["Laureates"].map(lambda v: not isinstance(v, int))]
if len(nonint):
    print("Non-numeric counts kept as source text:", nonint.to_dict("records"))
if no_country:
    print(f"Laureates with no country on the by-country page ({len(no_country)}):")
    for s in no_country:
        print("  ", s)

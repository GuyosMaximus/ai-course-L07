"""Build countries.xlsx from Wikipedia tables.

Run: uv run --with pandas --with lxml --with openpyxl --with requests python build_countries.py [download_dir]
"""
import io
import re
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import requests
from lxml import html as LH
from openpyxl import Workbook
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo

sys.stdout.reconfigure(encoding="utf-8")

WIKI = "https://en.wikipedia.org/wiki/"
HEADERS = {"User-Agent": "countries-xlsx-builder/1.0 (educational project; python-requests)"}
PAGES = {
    "pop": "List_of_countries_and_dependencies_by_population",
    "area": "List_of_countries_and_dependencies_by_area",
    "continent": "List_of_countries_by_continent",  # redirects to ..._sovereign_states_and_dependent_territories_by_continent
    "capital": "List_of_national_capitals",
}
OUT = Path(__file__).resolve().parent / "countries.xlsx"

# Variant spellings in the other pages -> the name used on the population page.
ALIASES = {
    "Bahamas, The": "Bahamas",
    "The Bahamas": "Bahamas",
    "Gambia, The": "Gambia",
    "The Gambia": "Gambia",
    "Congo, Democratic Republic of the": "Democratic Republic of the Congo",
    "Congo, Republic of the": "Republic of the Congo",
    "Congo": "Republic of the Congo",
    "Korea, North": "North Korea",
    "Korea, South": "South Korea",
    "East Timor": "Timor-Leste",
    "Falklands": "Falkland Islands",
    "Guernsey, Bailiwick of": "Guernsey",
    "United States Virgin Islands": "U.S. Virgin Islands",
    "Åland Islands": "Åland",
    "Saint Helena": "Saint Helena, Ascension and Tristan da Cunha",
}


def strip_notes(s):
    return re.sub(r"\[[^\]]*\]", "", str(s)).replace("\xa0", " ").strip()


def canon(name):
    """Footnotes and a trailing '(sovereign)' / '(disputed)' qualifier removed, then aliases applied."""
    n = re.sub(r"\s*\([^()]*\)$", "", strip_notes(name)).strip()
    return ALIASES.get(n, n)


def fetch(dl_dir):
    retrieved, pages = {}, {}
    for key, title in PAGES.items():
        r = requests.get(WIKI + title, headers=HEADERS, timeout=60)
        r.raise_for_status()
        (dl_dir / f"{title}.html").write_text(r.text, encoding="utf-8")
        pages[key] = r.text
        retrieved[key] = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    return pages, retrieved


def to_number(s):
    s = strip_notes(s).split("(")[0].replace(",", "").strip()
    try:
        return float(s)
    except ValueError:
        return None


def to_date(s):
    s = strip_notes(s)
    if s in ("", "nan"):
        return None
    try:
        return datetime.strptime(s, "%d %b %Y").date()
    except ValueError:
        return s  # partial date such as "2023" or "Dec 2026": keep the source text


def population(page):
    df = next(t for t in pd.read_html(io.StringIO(page)) if "Location" in t.columns)
    rows = []
    for _, r in df.iterrows():
        name = canon(r["Location"])
        if name in ("", "nan", "World"):
            continue
        pop = to_number(r["Population"])
        rows.append((name, int(pop) if pop is not None else None, to_date(r["Date"])))
    return rows


def area(page):
    df = next(t for t in pd.read_html(io.StringIO(page)) if "Country / dependency" in t.columns)
    total = next(c for c in df.columns if c.startswith("Total"))
    rows = []
    for _, r in df.iterrows():
        name = canon(r["Country / dependency"])
        if name in ("", "nan", "Earth"):
            continue
        rows.append((name, to_number(r[total])))
    return rows


def continents(page):
    """{country: [continents]} from the per-continent tables; the Antarctica section is skipped."""
    doc = LH.fromstring(page)
    result, cont = {}, None
    for el in doc.iter("h2", "table"):
        if el.tag == "h2":
            cont = el.get("id")
            continue
        if cont in (None, "Antarctica") or "wikitable" not in (el.get("class") or ""):
            continue
        for tr in el.xpath(".//tr"):
            tds = tr.xpath("./td")
            if not tds:
                continue
            text = strip_notes(tds[0].text_content())
            if not text or "→" in text or "↓" in text or "↑" in text:
                continue  # blank, cross-reference or group-marker rows
            name = canon(text.split(" – ")[0])
            result.setdefault(name, [])
            label = cont.replace("_", " ")
            if label not in result[name]:
                result[name].append(label)
    return result


def capitals(page):
    df = next(t for t in pd.read_html(io.StringIO(page)) if "Country/Territory" in t.columns)
    result = {}
    for _, r in df.iterrows():
        name, city = canon(r["Country/Territory"]), strip_notes(r["City/Town"])
        if city and city != "nan":
            result.setdefault(name, [])
            if city not in result[name]:
                result[name].append(city)
    return result


def write_sheet(wb, title, table_name, header, rows, formats=None):
    ws = wb.create_sheet(title)
    ws.append(header)
    for row in rows:
        ws.append(list(row))
    ref = f"A1:{get_column_letter(len(header))}{max(len(rows), 1) + 1}"
    tbl = Table(displayName=table_name, ref=ref)
    tbl.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showRowStripes=True)
    ws.add_table(tbl)
    ws.freeze_panes = "A2"
    for i, h in enumerate(header, 1):
        col = get_column_letter(i)
        width = max([len(str(h))] + [len(str(r[i - 1])) for r in rows if r[i - 1] is not None])
        ws.column_dimensions[col].width = min(width + 3, 70)
        for cell in ws[col][1:]:
            if formats and h in formats and not isinstance(cell.value, str):
                cell.number_format = formats[h]
    return ws


def main():
    dl_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(tempfile.mkdtemp(prefix="wiki_"))
    dl_dir.mkdir(parents=True, exist_ok=True)
    pages, retrieved = fetch(dl_dir)

    pop_rows = population(pages["pop"])
    area_rows = area(pages["area"])
    cont = continents(pages["continent"])
    caps = capitals(pages["capital"])
    info_rows = [(c, "; ".join(cont[c]), "; ".join(caps.get(c, [])) or None) for c in sorted(cont)]

    wb = Workbook()
    wb.remove(wb.active)
    write_sheet(wb, "Population", "tblPopulation", ["Country", "Population", "Date"], pop_rows,
                {"Population": "#,##0", "Date": "yyyy-mm-dd"})
    write_sheet(wb, "Area", "tblArea", ["Country", "Area_km2"], area_rows, {"Area_km2": "#,##0.##"})
    write_sheet(wb, "Info", "tblInfo", ["Country", "Continent", "Capital"], info_rows)
    src_rows = [
        ("Population", WIKI + PAGES["pop"], retrieved["pop"]),
        ("Area", WIKI + PAGES["area"], retrieved["area"]),
        ("Info", WIKI + PAGES["continent"], retrieved["continent"]),
        ("Info", WIKI + PAGES["capital"], retrieved["capital"]),
    ]
    write_sheet(wb, "Sources", "tblSources", ["Sheet", "URL", "Retrieved"], src_rows)
    wb.save(OUT)

    # Name-consistency report against the population page's names
    pop_names = {r[0] for r in pop_rows}
    print("Not on population page -> Area:", sorted({r[0] for r in area_rows} - pop_names))
    print("Not on population page -> Info:", sorted(set(cont) - pop_names))
    print("Info rows without capital:", [r[0] for r in info_rows if r[2] is None])
    print("Population rows missing a value:", [r[0] for r in pop_rows if r[1] is None or r[2] is None])
    print("Area rows missing a value:", [r[0] for r in area_rows if r[1] is None])
    print(f"\nSaved {OUT}")
    for ws in wb.worksheets:
        print(f"{ws.title}: {ws.max_row - 1} rows")


if __name__ == "__main__":
    main()

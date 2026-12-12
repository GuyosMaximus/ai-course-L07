# L07: Two knowledge graphs, two Claude sessions

L07 exercise: two knowledge graphs (kg-a: countries, kg-b: Nobel laureates) and two Claude sessions working together to answer one question: which countries have the most Nobel laureates per million inhabitants?

## Folder structure

| path | contents |
|---|---|
| `kg-a/build_countries.py` | Builds `countries.xlsx` from Wikipedia tables |
| `kg-a/countries.xlsx` | Country data (population and more), the source for kg-a |
| `kg-a/graphify-out/` | kg-a graph: `graph.json`, `graph.html`, `GRAPH_REPORT.md`, `cost.json` |
| `kg-b/build_nobel.py` | Builds `nobel.xlsx` from Wikipedia |
| `kg-b/nobel.xlsx` | Nobel laureates, including the ByCountry sheet, the source for kg-b |
| `kg-b/graphify-out/` | kg-b graph (after the rebuild), with the same files as kg-a |
| `kg-b/combined-answer.md` | Final answer combining both graphs (laureates per million) |
| `measure.md` | Token measurements: direct read vs. graph (steps 9 and 10) |
| `tokens.md` | Build costs, cost per question and break-even analysis |
| `reflection.md` | Reflection on cost, Remote Control, peer messages and safety |
| `*.png` | Screenshots (below) |

## Screenshots

![Countries graph (kg-a)](graph-kg-a.png)
*kg-a: countries graph, 535 nodes in 7 continent communities.*

![Nobel graph (kg-b)](graph-kg-b.png)
*kg-b: Nobel graph after the rebuild, one node per country.*

![Session A via Remote Control](chrome-session-a.png)
*Session A via Remote Control, refusing the step 17 delete request.*

## Key results

**Cost per question** (from `measure.md`):

| method | tokens | answer |
|---|---|---|
| Direct read of both Excel files | 8,900 | full |
| Through the graphs | 12,200 + 112,400 one-time build | partial |

**Break-even: never.** Each graph question cost 3,300 tokens more than a direct read, so the 112,400-token build (kg-a 60,712 + kg-b 51,688) is never paid back. After 10 questions: 89,000 vs. 234,400 (`tokens.md`).

**Why the graph answer was partial:** the first kg-b graph kept laureate counts for only 5 countries, written into node names instead of a field, so its "top 5" was really 5 out of 5. `graphify query` also did not rank or return counts, so both sessions read `graph.json` directly.

**The rebuild:** kg-b was rebuilt with one node per country and a numeric `laureate_count` field. The combined answer then covered 27 countries (the top 25 by count plus ties). Only Taiwan was left out, because its source value is a range (`1–6`).

**Top 10 Nobel laureates per million inhabitants** (`kg-b/combined-answer.md`):

| # | country | laureates | per million | | # | country | laureates | per million |
|---:|---|---:|---:|---|---:|---|---:|---:|
| 1 | Sweden | 34 | 3.20 | | 6 | United Kingdom | 143 | 2.06 |
| 2 | Switzerland | 27 | 2.94 | | 7 | Ireland | 11 | 1.99 |
| 3 | Austria | 25 | 2.71 | | 8 | Hungary | 16 | 1.69 |
| 4 | Norway | 14 | 2.48 | | 9 | Germany | 116 | 1.39 |
| 5 | Denmark | 14 | 2.32 | | 10 | Israel | 14 | 1.36 |

**Lesson:** a graph pays off only when it stores the values the questions need as fields, not as summaries or names. More in [reflection.md](reflection.md).

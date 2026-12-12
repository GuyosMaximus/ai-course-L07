# Token cost: direct reads vs. knowledge graphs

Sources: `measure.md` (rows 9 and 10), `kg-a/graphify-out/cost.json`, `kg-b/graphify-out/cost.json`.

## One-time build cost

| graph | source | tokens |
|---|---|---|
| kg-a | countries.xlsx | 60,712 |
| kg-b | nobel.xlsx | 51,688 |
| **both** | | **112,400** |

## Cost per question

| method | cost per question | answer (full / partial) |
|---|---|---|
| Direct reads of both Excel files (row 9) | 8,900 | full* |
| Build both graphs + graph queries (row 10) | 12,200 + 112,400 one-time build | partial |

\* The note in `measure.md` says only row 10 was partial.

## Break-even

Total tokens after N questions:

- Direct reads: 8,900 × N
- Graph: 112,400 + 12,200 × N

The graph is cheaper only if 112,400 + 12,200N < 8,900N. That never happens: each graph question costs 3,300 more than a direct read, so the gap grows with every question. After 10 questions, direct reads total 89,000 and the graph totals 234,400.

**Break-even: never** (with these measurements).

The graph pays off only when a graph question costs less than a direct read:
N = 112,400 / (8,900 − graph cost per question).
For example, if a graph question cost 2,000 tokens, the graph would become cheaper from question 17 (112,400 / 6,900 = 16.3). This is a hypothetical, not a measurement.

Caveats:

- Row 10 includes extra Python reads of `graph.json` after `graphify query` found no population data, so a clean graph query could cost less. There is only one measurement per method.
- Even a cheaper graph query would still give a partial answer: kg-b stores laureate counts for only 5 countries.
- The per-question figures measure how much the main session's context grew. The build figures are subagent token totals; kg-a's cost.json notes that the input/output split is unavailable.

## When would I build a graph?

I would build a graph when the same data will be asked about many times and a graph query is clearly cheaper than reading the source files, so the one-time build cost is paid back. The graph also has to keep the actual values as structured fields, as kg-a does with population. If it summarizes them into a few node names, as kg-b did, the answers come out partial. For a one-off question over two small spreadsheets, like this one, reading the files directly is cheaper and gives the full answer.

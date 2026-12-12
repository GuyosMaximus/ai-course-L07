# Graph Report - kg-a  (2026-12-10)

## Corpus Check
- 1 files · ~0 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 537 nodes · 556 edges · 7 communities
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- Africa
- Asia
- Europe
- North America
- Oceania
- South America
- Transcontinental

## God Nodes (most connected - your core abstractions)
1. `Europe` - 64 edges
2. `Africa` - 63 edges
3. `Asia` - 61 edges
4. `North America` - 45 edges
5. `Oceania` - 41 edges
6. `South America` - 17 edges
7. `British Indian Ocean Territory` - 4 edges
8. `Indonesia` - 4 edges
9. `South Africa` - 4 edges
10. `Abkhazia` - 3 edges

## Surprising Connections (you probably didn't know these)
- `Abkhazia` --located_in--> `Asia`  [EXTRACTED]
  countries.xlsx → countries.xlsx  _Bridges community 6 → community 1_
- `Abkhazia` --located_in--> `Europe`  [EXTRACTED]
  countries.xlsx → countries.xlsx  _Bridges community 6 → community 2_
- `Bouvet Island` --located_in--> `Africa`  [EXTRACTED]
  countries.xlsx → countries.xlsx  _Bridges community 0 → community 6_
- `Ashmore and Cartier Islands` --located_in--> `Oceania`  [EXTRACTED]
  countries.xlsx → countries.xlsx  _Bridges community 4 → community 6_
- `Clipperton Island` --located_in--> `North America`  [EXTRACTED]
  countries.xlsx → countries.xlsx  _Bridges community 3 → community 6_

## Communities (7 total, 0 thin omitted)

### Community 0 - "Africa"
Cohesion: 0.02
Nodes (120): Abidjan, Abuja, Accra, Addis Ababa, Algiers, Antananarivo, Asmara, Bamako (+112 more)

### Community 1 - "Asia"
Cohesion: 0.02
Nodes (90): Abu Dhabi, Aden, Amman, Ashgabat, Baghdad, Bandar Seri Begawan, Bangkok, Beijing (+82 more)

### Community 2 - "Europe"
Cohesion: 0.02
Nodes (106): Amsterdam, Andorra la Vella, Athens, Belgrade, Berlin, Bern, Bratislava, Brussels (+98 more)

### Community 3 - "North America"
Cohesion: 0.02
Nodes (90): Basse-Terre, Basseterre, Belmopan, Brades, Bridgetown, Castries, Charlotte Amalie, Cockburn Town (+82 more)

### Community 4 - "Oceania"
Cohesion: 0.03
Nodes (60): Adamstown, Alofi, Apia, Avarua, Canberra, Funafuti, Hagåtña, Honiara (+52 more)

### Community 5 - "South America"
Cohesion: 0.06
Nodes (32): Asunción, Bogotá, Brasília, Buenos Aires, Caracas, Cayenne, Georgetown, King Edward Point (+24 more)

### Community 6 - "Transcontinental"
Cohesion: 0.02
Nodes (39): Ankara, Astana, Baku, Cairo, Diego Garcia, Episkopi Cantonment, Flying Fish Cove, Jakarta (+31 more)

## Knowledge Gaps
- **274 isolated node(s):** `Sukhumi`, `Kabul`, `Episkopi Cantonment`, `Tirana`, `Algiers` (+269 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 274 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Asia` connect `Asia` to `Transcontinental`?**
  _High betweenness centrality (0.588) - this node is a cross-community bridge._
- **What connects `Sukhumi`, `Kabul`, `Episkopi Cantonment` to the rest of the system?**
  _274 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Africa` be split into smaller, more focused modules?**
  _Cohesion score 0.016666666666666666 - nodes in this community are weakly interconnected._
- **Why does `Africa` connect `Africa` to `Transcontinental`?**
  _High betweenness centrality (0.491) - this node is a cross-community bridge._
- **Should `Asia` be split into smaller, more focused modules?**
  _Cohesion score 0.02247191011235955 - nodes in this community are weakly interconnected._
- **Why does `Oceania` connect `Oceania` to `Transcontinental`?**
  _High betweenness centrality (0.460) - this node is a cross-community bridge._
- **Should `Europe` be split into smaller, more focused modules?**
  _Cohesion score 0.018867924528301886 - nodes in this community are weakly interconnected._
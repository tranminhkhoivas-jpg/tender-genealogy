# Kohesio programmatic access: tested 2026-11-28

Scope: keyless programmatic access to Kohesio project data, for looking up the EU-funded projects of a beneficiary organisation. All calls below were run from the Bash tool; responses are real and trimmed.

## Summary

| Need | Working method | Keyless | Beneficiary name | Public date |
|---|---|---|---|---|
| Projects of a country, with dates and budgets, for bulk work | Kohesio JSON API `GET /api/projects` (list) | yes | no (list), yes via detail call | no |
| Full beneficiary and budget per project | Kohesio JSON API `GET /api/projects/{Qid}` (detail) | yes | yes (`beneficiaries[]`) | no |
| Bulk CSV of projects (filter by keywords, etc.) | `GET /api/projects/download/csv` | yes | no | no |
| Bulk open-data table (CC0) | Socrata `557j-pmg8` (2014-2020 Kohesio projects) | yes | yes, but NULL for Poland, Romania and most other countries | no |

Best method for "projects of beneficiary X" in Poland or Romania: enumerate projects by country through the Kohesio list endpoint, then call the detail endpoint per project and filter `beneficiaries[].beneficiaryLabel` locally. Keyword search does not match beneficiary names (tested). Socrata cannot be used for Poland or Romania because its beneficiary field is empty there.

## Endpoints that do not work

- `https://kohesio.ec.europa.eu/api/facet/eu/search/project`: 404 (as already known).
- `https://query.kohesio.ec.europa.eu/`: DNS does not resolve ("Could not resolve host").
- `https://linkedopendata.eu/sparql`: HTTP 403 "Forbidden" with and without a browser User-Agent. Not usable keyless from this environment.
- `https://kohesio.ec.europa.eu/` and `/en`: 302/301 redirects to `/en/` (the site is an Angular SPA; the HTML contains no data).
- `https://kohesio.ec.europa.eu/api/` (root): returns the SPA HTML shell, not an API.
- `GET /api/queries/regions`: 400 `{"status":400,"error":"Thematic objective not found"}`. Not investigated further.
- Socrata SoQL `upper(beneficiary_name) like ...`: silently returns `[]`. Use plain `like` with the exact case.
- Socrata `beneficiary_name like '%Białystok%'` and `'%Biał%'`: `[]`. Dataset has no such beneficiary (see below); the Polish diacritics are not the cause.
- Kohesio `keywords` search for a beneficiary name: `keywords=FUNDACJA AKTYWIZACJA` returned `numberResults: 0`, although that name is the beneficiary of project Q117190 in the detail API. Keyword search does not index beneficiary names.
- Kohesio `keywords=Gmina Białystok`: `numberResults: 0`. Keyword `Białystok` alone matches project titles, not beneficiaries.

## Working method 1: Kohesio frontend JSON API (keyless, no auth)

The site's own frontend calls these endpoints (found in the bundle `main.636f5f58a909764f.js`, base URL `/api`, see `environment` object). Filter names are from `getProjectsFilters()` in the bundle.

### 1a. List projects by country

```bash
curl -sG "https://kohesio.ec.europa.eu/api/projects" \
  --data-urlencode "country=https://linkedopendata.eu/entity/Q13" \
  --data-urlencode "offset=0" --data-urlencode "limit=2" --data-urlencode "language=en"
```

Country entity IDs (from `GET /api/map/search`, field `subregions[].region`): Poland `Q13`, Romania `Q28`, Germany `Q22`. Tested: Poland returns `numberResults: 120980`.

Trimmed real response (Poland, 2 of 120980):

```json
{"numberResults":120980,"list":[{"link":"https://linkedopendata.eu/entity/Q85988","item":"Q85988", "labels":["..."], "startTimes":["..."],"endTimes":["..."],"euBudgets":["..."],"totalBudgets":["..."],"countrycode":["PL"], "...":"..."}, {"item":"Q85869","...":"..."}]}
```

The list record has `link`, `item`, `labels`, `startTimes`, `endTimes`, `totalBudgets`, `euBudgets`, `countrycode`, `coordinates`, `objectiveIds`, `descriptions`. It does NOT contain beneficiary names. Page size: `limit=1000` works (returned 1000 items; `numberResults` for all projects = 2,277,418).

Other list filters (from the bundle): `keywords`, `region`, `theme`, `policyObjective`, `fund`, `program`, `categoryOfIntervention`, `budgetSmallerThan`, `budgetBiggerThan`, `budgetEUSmallerThan`, `budgetEUBiggerThan`, `startDateAfter`, `endDateBefore`, `beneficiaryType` (`public`|`private`), `programmingPeriod`, `nuts3`, `interreg`, `sort`.

### 1b. Project detail, including beneficiaries

```bash
curl -sG "https://kohesio.ec.europa.eu/api/projects/Q117190" \
  --data-urlencode "id=https://linkedopendata.eu/entity/Q117190" --data-urlencode "language=en"
```

Real response (trimmed to the fields that matter; key names exact):

```json
{"label":"Mom’s not SAMA anymore!","item":"Q117190",
 "link":"https://linkedopendata.eu/entity/Q117190",
 "countryLabel":["Poland"],"countryCode":["PL"],
 "startTime":"2018-01-01","endTime":"2019-09-30",
 "budget":"+167340.26","euBudget":"+142239.22","cofinancingRate":"85",
 "beneficiaries":[{"beneficiaryLabel":"FUNDACJA AKTYWIZACJA",
   "link":"https://linkedopendata.eu/entity/Q2515551","transliteration":null,"website":"","wikidata":""}],
 "managingAuthorityLabel":"...","programmingPeriod":"2014-2020",
 "funds":[{"id":"ESF","label":"European Social Fund"}],
 "themeLabels":["Social inclusion"],"policyLabels":["Social Europe"],
 "description":"...","region":"...","coordinates":["Point(...)"]}
```

A second example with a Romanian beneficiary (`Q4611021`): `beneficiaries[0].beneficiaryLabel = "JUDETUL BIHOR- Consiliul Judetean Bihor"`, `countryLabel = ["Romania"]`, `startTime = "2022-03-01"`, `endTime = "2023-12-31"`, `budget = "+1568823.8"`, `euBudget = "+1568823.8"`.

Field mapping to the requested output:

- project title: `label`
- beneficiary name: `beneficiaries[].beneficiaryLabel` (may be several)
- country: `countryLabel` (array; may be multiple)
- start date: `startTime` (YYYY-MM-DD)
- end date: `endTime` (YYYY-MM-DD)
- total budget: `budget` (string with leading `+`, EUR; strip the `+`)
- EU contribution: `euBudget` (same format)
- project URL: `https://kohesio.ec.europa.eu/en/projects/{item}`. Verified HTTP 200 for `/en/projects/Q4301929`; the frontend builds the URL the same way (`currentUrl + "/projects/" + item`).
- public date: not in any endpoint tested.

Detail calls are one per project; no rate limit was documented in the bundle or the responses I received. Not verified: server-side throttling at volume. Use small batches and a delay.

### 1c. Map search (country/region entity IDs)

```bash
curl -sG "https://kohesio.ec.europa.eu/api/map/search" \
  --data-urlencode 'boundingBox={"_southWest":{"lat":33.9,"lng":-28.5},"_northEast":{"lat":70.1,"lng":68.8}}' \
  --data-urlencode "zoom=4" --data-urlencode "language=en"
```

Returns `subregions[]` with `region` (entity URL) and `regionLabel` (country), and `count`. Used only to get country entity IDs.

### 1d. Keyword CSV export (bulk, no beneficiary column)

```bash
curl -sG "https://kohesio.ec.europa.eu/api/projects/download/csv" \
  --data-urlencode "keywords=Bihor" --data-urlencode "language=en" -o projects.csv
```

Tested: HTTP 200, `text/csv`, 624,836 bytes. Header row:

```
ID,PROJECT NAME,TOTAL BUDGET,AMOUNT EU SUPPORT,START DATE,END DATE,COUNTRY,SUMMARY,HIGHLIGHTED
Q6846065,"Regional project for the development of water and wastewater infrastructure in Bihor County, ...","46115806,10","39198435,19",2022-12-05,2023-12-31,RO,"The overall objective ...",...
```

Budgets use a comma as decimal separator. No beneficiary column, so the CSV is not enough for beneficiary lookup alone.

## Working method 2: Socrata open-data table (CC0, keyless)

Dataset: "2014-2020 Kohesio projects", id `557j-pmg8`, on `https://cohesiondata.ec.europa.eu` (Socrata). Metadata: license CC0 1.0 (public domain), attribution "European Commission - Directorate General for Regional and Urban Policy", `rowsUpdatedAt` 1733762147 (2024-12-09). Total rows 1,967,976 (`count(*)`).

Columns (exact): `operation_unique_identifier` (url, linkedopendata entity), `operation_name_english`, `operation_name_programme_language`, `country`, `postal_code`, `operation_start_date`, `operation_end_date`, `cofinancing_rate`, `total_eligible_expenditure_amount`, `total_eligible_expenditure_currency`, `project_eu_budget`, `beneficiary_unique_identifier` (url), `beneficiary_name`, `location_indicator_latitude_longitude`, `category_of_intervention`, `category_label`, `thematic_objective_id`, `thematic_objective_label`, `policy_objective_id`, `policy_objective_label`, `fund_code`, `fund_name`, `programme_code`, `programme_name`, `region`, `nuts3_code`, `programming_period`, `operation_summary_english`, `operation_summary_programme_language`, `managingauthority`.

Working example (beneficiary filter with plain `like`):

```bash
curl -sG "https://cohesiondata.ec.europa.eu/resource/557j-pmg8.json" \
  --data-urlencode "\$where=beneficiary_name like '%Gmina%'" \
  --data-urlencode "\$select=beneficiary_name,country" --data-urlencode "\$limit=3"
```

Real response:

```json
[{"beneficiary_name":"Gmina Miejska Jarosław","country":"Poland|Slovakia"}]
```

Coverage problem (tested): `beneficiary_name IS NULL` for 1,337,612 rows; `IS NOT NULL` for 630,364. Non-null beneficiaries exist for Germany (333,047), Portugal (171,116), Greece (49,949), Hungary (46,421), Netherlands (13,905), Slovakia (10,226), Cyprus, Ireland. Poland and Romania have no beneficiary names in this table (`country='Poland'` grouped by beneficiary returns a single row with no name). So this dataset cannot answer the Polish municipality or Romanian hospital questions. The Kohesio API detail route does return their beneficiaries.

Field mapping: title `operation_name_english`, beneficiary `beneficiary_name`, country `country`, start `operation_start_date`, end `operation_end_date`, total `total_eligible_expenditure_amount` (+ `total_eligible_expenditure_currency`), EU `project_eu_budget`, URL `operation_unique_identifier.url` (linkedopendata entity, not the Kohesio page), public date: none.

The 2021-2027 period is not in this dataset; the catalogue search found other 2021-2027 Socrata datasets (aggregate financial data), none with project-level beneficiaries.

## Test results for the two example organisations

- "Spitalul Clinic Judetean de Urgenta" (Romania): Kohesio keyword search returns 2 hits (Q4301929, Q4301914), both are Interreg Romania-Hungary health projects with beneficiary "Bihor County Council" (Q4301914 `beneficiaries[0].beneficiaryLabel = "Bihor County Council"`), not the hospital. The hospital name did not appear in the tested beneficiaries. Not found.
- "Gmina Białystok" (Poland): Kohesio keyword `Gmina Białystok` 0 hits; keyword `Białystok` matches titles only (e.g. Q85828 expressway). Socrata has no Polish beneficiary names. Not found by name. To find it, enumerate Poland (`country=Q13`, 120,980 projects) and filter detail `beneficiaries[]` locally. Expensive: one detail call per project.

## Not available

- Public date of a project or grant: not in the list, detail, CSV or Socrata fields. The Socrata `rowsUpdatedAt` is dataset-level, not per project.
- Beneficiary search by name via Kohesio keywords: not supported.
- Beneficiary names for Poland and Romania in Socrata: empty.
- SPARQL endpoint (`linkedopendata.eu/sparql`): 403. Not usable keyless from this environment.
- Kohesio's own terms of use and an official rate limit: not located in the bundle or responses; not verified. Socrata is CC0 (metadata); Socrata's unauthenticated throttling was not tested.

## Not verified

- Full pagination of the Poland/Romania enumeration (only the first page was fetched).
- Throughput of per-project detail calls at volume (rate limiting).
- Whether the list endpoint's `keywords` matches beneficiary text in any field other than title/description (tested only with a beneficiary name not in the title: no match).

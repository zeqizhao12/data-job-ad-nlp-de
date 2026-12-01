# Data flow

How the data moves from the source to the web app: what each step reads and writes,
what it hands over to the next step, and how the step was checked.

```mermaid
flowchart TD
    API["Job search of the Bundesagentur für Arbeit<br/>(unofficial interface, see bundesAPI)"]

    subgraph RAW["data/raw/ — not published"]
        R1["search_results.json + details.jsonl<br/>snapshot 7 Oct 2026"]
        R2["search_results.json + details.jsonl<br/>snapshot 19 Nov 2026 (raw/2026-11-19/)"]
    end

    subgraph PROC["data/processed/ — not published"]
        C["jobs_data_roles.pkl<br/>1,777 data-role ads"]
        L["label_sample.csv — 100 hand-labelled ads<br/>label_sample_second.csv — 30 ads, second annotator"]
        E["jobs_extracted.pkl<br/>1,768 ads with roles, skills, barriers, language"]
    end

    subgraph PUB["published in this repository"]
        FIG["reports/figures/<br/>7 charts"]
        APP["app/data/role_skills.csv — 276 rows<br/>app/data/role_barriers.csv — 6 rows"]
        TEST["tests/test_app_tables.py<br/>run by GitHub Actions on every push"]
        WEB["Streamlit web app<br/>data-jobs-de.streamlit.app"]
    end

    API -->|"01_collect"| R1
    API -->|"01_collect"| R2
    R1 -->|"02_cleaning"| C
    R2 -->|"02_cleaning"| C
    C -.->|"random sample"| L
    L -.->|"precision, recall, Cohen's kappa"| C
    C -->|"03_extraction"| E
    E -->|"04_analysis"| FIG
    E -->|"04_analysis: aggregate per role"| APP
    APP --> TEST
    APP --> WEB
```

Solid arrows carry data; dotted arrows are quality checks.

## Steps and handovers

| Step | Reads | Writes | What the next step can rely on | How the step was checked |
|---|---|---|---|---|
| `01_collect` | job search: result lists per search term, then the full text per ad | `search_results.json`, `details.jsonl` per snapshot | every ad found by the search terms, with its full text; one file pair per snapshot | results counted per search term; failed requests retried; an interrupted download resumes where it stopped |
| `02_cleaning` | both snapshots | `jobs_data_roles.pkl` | one row per job profile; location in Germany; exact and near-duplicate copies removed (count kept in `n_copies`); data role according to title rule v3 | title rule against 100 hand-labelled ads (precision 0.88, recall 0.85); second annotator on 30 ads (kappa 0.37); every rule revision re-checked on the unlabelled data |
| `03_extraction` | `jobs_data_roles.pkl` | `jobs_extracted.pkl` | 9 ads removed that matched only through the employer name "NTT DATA"; one role and one seniority level per ad; True/False columns per skill (mentioned, required, nice-to-have); entry barriers; ad language | skills: 108 of 110 spot-checked hits correct; required vs. nice-to-have: 28 of 30; entry barriers: 53 of 58; ad language: second method agrees on 1,767 of 1,768 |
| `04_analysis` | `jobs_extracted.pkl` | `reports/figures/*.png`, `app/data/*.csv` | **aggregated tables only, no ad text**: one row per role and skill, one row per role | results recomputed under alternative cleaning decisions (newcomer-friendly share changes by at most 0.4 percentage points, skill rankings stay almost the same); automated checks on the app tables (see below) |
| web app | `app/data/*.csv` | — | — | the app runs without the raw data |

## What is published and what is not

| Data | Published | Why |
|---|---|---|
| Raw ads and full texts | no | they belong to the Bundesagentur and the employers; `01_collect` recreates them |
| Cleaned and extracted ad-level data | no | contains the ad texts |
| Hand-labelled samples | no | contain the ad texts |
| Aggregated app tables | yes | shares per role, no text and no single ads |
| Charts | yes | aggregated |

## Automated checks

`tests/test_app_tables.py` checks the two tables the web app depends on, so that a
change in the notebooks cannot silently break the app:

- the expected columns, six roles and 46 skills, and no missing values
- exactly one row per role and skill (276 rows)
- shares between 0 and 1
- consistent counts: the same number of ads for a role in both tables, 1,768 ads in total
- logical consistency: a skill cannot be required or nice-to-have in more ads than mention it

The checks run on every push through GitHub Actions (`.github/workflows/checks.yml`).

Column definitions are in the [data dictionary](data_dictionary.md).

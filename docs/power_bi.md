# Power BI report

A one-page report on the same 1,768 data-role ads as the web app: which skills each
role asks for, and how many of them are required or only nice-to-have. Built in Power
BI Desktop with Power Query, a two-table data model and DAX measures.

![Report page](../reports/power_bi/report.png)

## What a user can do with it

- **Choose a role** with the slicer at the top. Every visual on the page follows the
  selection.
- **Compare roles at a glance** in the heatmap: the ten most frequent skills as rows, one
  column per role, darker = more ads ask for the skill.
- **See how firm a requirement is** in the bar chart: for the ten most frequent skills,
  the share of ads that require each skill and the share that list it only as
  nice-to-have.
- **Read the two key numbers** on the cards: how many ads are in the current selection,
  and what share of them ask for SQL.

Example: selecting *BI / Analytics* shows 175 ads, and the SQL card rises from 41% for
all data roles to 65%.

## Data model

```mermaid
erDiagram
    ads ||--o{ ad_skills : "ad_id"
    ads {
        text ad_id PK
        text title
        text employer
        text role
        text seniority
        text city
        text state
        date date
        date snapshot
        text language
    }
    ad_skills {
        text ad_id FK
        text skill
        text status
    }
```

| Table | Rows | One row is | Columns |
|---|---|---|---|
| `ads` | 1,768 | one job ad | reference number, title, employer, role, seniority, city, state, date of first publication, snapshot, ad language |
| `ad_skills` | 7,984 | one skill mentioned in one ad | reference number, skill (one of 46), status (`Pflicht` = required, `Nice-to-have`) |

- **Relationship:** `ad_skills[ad_id]` → `ads[ad_id]`, many-to-one, filtering from `ads`
  to `ad_skills`. Selecting a role in `ads` therefore filters the skills.
- **Why a long skills table:** the source file has one column per skill (46 columns).
  In that shape, every chart would need 46 fields. Power Query unpivots the columns into
  one `skill` column and one `status` column, so a single field can go on an axis, a
  legend or a slicer.
- **Ads without any of the 46 skills** (130 ads) have no row in `ad_skills`, but they
  still count in the denominator, because the shares are computed on `ads`.

## Power Query steps

**`ads`**: load `ads.csv` → promote headers → set data types → trim spaces in all text
columns → remove empty rows.

**`ad_skills`**: load `ad_skills_wide.csv` (one column per skill) → promote headers →
set data types → **unpivot** the 46 skill columns into `skill` and `status` → remove
rows with an empty status (skill not mentioned).

## DAX measures

| Measure | DAX | What it computes |
|---|---|---|
| Anzahl Anzeigen (number of ads) | `COUNTROWS(ads)` | ads in the current selection |
| Anzeigen mit Skill (ads with the skill) | `DISTINCTCOUNT(ad_skills[ad_id])` | ads that mention the skill in context; distinct, so an ad counts once |
| Anteil (share) | `DIVIDE([Anzeigen mit Skill], [Anzahl Anzeigen])` | share of ads that mention the skill at all |
| Anteil Pflicht (share required) | `DIVIDE(CALCULATE([Anzeigen mit Skill], ad_skills[status] = "Pflicht"), [Anzahl Anzeigen])` | share of ads that require the skill |
| Anteil Nice-to-have (share nice-to-have) | `DIVIDE(CALCULATE([Anzeigen mit Skill], ad_skills[status] = "Nice-to-have"), [Anzahl Anzeigen])` | share of ads that list it only as nice-to-have |
| Nice-Anteil der Nennungen (nice-to-have share of mentions) | `DIVIDE(CALCULATE([Anzeigen mit Skill], ad_skills[status] = "Nice-to-have"), [Anzeigen mit Skill])` | of the ads that mention the skill, how many only as nice-to-have |
| Anteil SQL (share SQL) | `DIVIDE(CALCULATE([Anzeigen mit Skill], ad_skills[skill] = "SQL"), [Anzahl Anzeigen])` | share of ads that mention SQL, for the card |

`DIVIDE` returns blank instead of an error when a selection contains no ads.
`CALCULATE` changes the filter context: it counts the ads with the skill *within* the
role, seniority or snapshot the user has selected.

## Check against the Python pipeline

The report's numbers were compared with the published app tables
(`app/data/role_skills.csv`) for all 276 combinations of role and skill. Mentioned,
required and nice-to-have shares agree to within 0.0005, which is the rounding of the
app tables.

## Visuals

| Visual | Fields |
|---|---|
| Card | Anzahl Anzeigen |
| Card | Anteil SQL |
| Slicer | `ads[role]` |
| Matrix with colour scale (heatmap) | rows `ad_skills[skill]` (top 10 by Anteil), columns `ads[role]`, values Anteil |
| Stacked bar chart | axis `ad_skills[skill]` (top 10 by Anteil), legend `ad_skills[status]`, values Anteil |

![Heatmap of skill shares by role](../reports/power_bi/heatmap.png)

# Data dictionary

Definitions of every table and column in the project (the Power BI model is described in
[power_bi.md](power_bi.md)), the allowed values, and where
each column comes from. The order follows the [data flow](data_flow.md).

Contents:

1. [App tables (published)](#1-app-tables-published)
2. [Cleaned ads: `jobs_data_roles.pkl`](#2-cleaned-ads-jobs_data_rolespkl)
3. [Extracted information: `jobs_extracted.pkl`](#3-extracted-information-jobs_extractedpkl)
4. [Controlled vocabularies](#4-controlled-vocabularies)
5. [Skill dictionary](#5-skill-dictionary)
6. [Codebook for the hand labels](#6-codebook-for-the-hand-labels)

**Unit of analysis.** One row is one *job profile*: an ad text counted once, even if
the employer published it several times or under several reference numbers.

---

## 1. App tables (published)

Written by `04_analysis`, read by `app/app.py`. Shares are between 0 and 1, rounded
to three decimals.

### `app/data/role_skills.csv` — one row per role and skill (6 × 46 = 276 rows)

| Column | Type | Definition |
|---|---|---|
| `role` | text | one of the six roles, see [roles](#role) |
| `skill` | text | one of the 46 standard skill names, see [skill dictionary](#5-skill-dictionary) |
| `n_ads` | integer | number of ads for this role (the same in every row of the role) |
| `share_mentioned` | share | ads of the role that mention the skill anywhere in the text |
| `share_required` | share | ads that mention the skill at least once without a hedge ("required") |
| `share_nice` | share | ads that mention the skill only with a hedge such as "idealerweise", "von Vorteil", "a plus" ("nice-to-have") |

`share_required` and `share_nice` exclude each other. Their sum can be slightly lower
than `share_mentioned`, when a skill name is split across two text units.

### `app/data/role_barriers.csv` — one row per role (6 rows)

| Column | Type | Definition |
|---|---|---|
| `role` | text | one of the six roles |
| `n_ads` | integer | number of ads for this role; the six values add up to 1,768 |
| `newcomer_friendly` | share | junior title, **or** an entry signal in the text ("Berufseinsteiger", "Quereinsteiger", "graduate" …), **or** 1–2 years of experience required |
| `junior_title` | share | seniority from the title is *junior* |
| `years_3_plus` | share | experience requirement is 3–4 years, 5+ years, or "several years" without a number |
| `degree` | share | the text mentions a university degree (Studium, Bachelor, Master, Diplom, degree …) |
| `alt_path` | share | the text accepts an alternative to the degree ("vergleichbare Qualifikation", "or equivalent experience", completed vocational training …) |
| `german_fluent` | share | German required at C1/C2 or "fluent / native" |
| `german_not_mentioned` | share | the ad does not mention German at all |
| `english_ad` | share | the ad is written in English |

---

## 2. Cleaned ads: `jobs_data_roles.pkl`

Written by `02_cleaning`. Not published (contains the ad texts). 1,777 rows.

### Fields from the source (Bundesagentur für Arbeit)

| Column | Type | Definition | Note |
|---|---|---|---|
| `referenznummer` | text | the Bundesagentur's reference number of the ad | **not a stable ID for a job:** 120 jobs reappeared under a new reference number between the snapshots; duplicates are therefore matched on the text |
| `stellenangebotsTitel` | text | job title as written by the employer | basis for the data-role rule, role and seniority |
| `firma` | text | employer | missing in one ad |
| `hauptberuf` | text | official occupation assigned to the ad | **not used as a filter:** it turned out to be unreliable for data roles |
| `stellenangebotsBeschreibung` | text | full ad text (Markdown) | basis for skills and entry barriers |
| `stellenlokationen` | list | all locations of the ad, each with address and coordinates | the job search seems to cut lists off at ten |
| `datumErsteVeroeffentlichung` | date | date the ad was first published | |
| `vertragsdauer` | category | permanent, fixed-term, or no information | 35% give no information |
| `arbeitszeitVollzeit` | true / false / empty | full-time | |
| `homeofficemoeglich` | true / false / empty | home office possible | empty means "not stated", not "no" |
| `istPrivateArbeitsvermittlung` | true / false / empty | posted by a private recruitment agency | |
| `suchbegriffe` | list | the search terms that found the ad, from both snapshots | |

### Columns added during cleaning

| Column | Type | Definition |
|---|---|---|
| `collected` | date | day the ad's text was collected: 2026-10-07 or 2026-11-19 |
| `n_snapshots` | integer | in how many snapshots the search found the ad (1 or 2) |
| `age_days` | integer | days between first publication and collection |
| `n_locations` | integer | number of locations listed in the ad |
| `postcode`, `city`, `state`, `country` | text | address of the **first** location |
| `n_copies` | integer | how many copies of the same ad text were found before de-duplication |
| `adjacent` | true / false | title names a role where data is part of the job but not its core (teaching, database administration, data quality, data stewardship, data governance) |

**Rows removed in this step:** ads outside Germany (110), exact copies of the same
text (203), near-duplicates with a text similarity of at least 0.95 (87), and ads that
do not pass the data-role rule. See [the summary in the README](../README.md#data).

---

## 3. Extracted information: `jobs_extracted.pkl`

Written by `03_extraction`. Not published. 1,768 rows: the 1,777 cleaned ads minus 9
that matched the data-role rule only through the employer name "NTT DATA".

| Column | Type | Definition |
|---|---|---|
| `text` | text | readable ad text: HTML entities decoded, Markdown symbols removed, whitespace collapsed |
| `role` | category | role from the title, see [roles](#role) |
| `seniority` | category | level from the title, see [seniority](#seniority) |
| `skills` | list | standard names of all skills mentioned in the text |
| `skill_<name>` | true / false | the text mentions the skill (46 columns) |
| `req_<name>` | true / false | the skill is mentioned at least once without a hedge (46 columns) |
| `nice_<name>` | true / false | the skill is mentioned, but only with a hedge (46 columns) |
| `exp_years` | number | lowest number of years of experience stated in the text (1–15); empty if none |
| `exp_level` | category | see [experience level](#experience-level) |
| `entry_signal` | true / false | the text addresses newcomers ("Berufseinsteiger", "Quereinsteiger", "erste Berufserfahrung", "entry level", "graduate" …) |
| `degree` | true / false | the text mentions a university degree |
| `phd` | true / false | the text mentions a doctorate (Promotion, PhD …) |
| `alt_path` | true / false | the text accepts an alternative to the degree |
| `german` | category | highest German requirement in the text, see [German level](#german-level) |
| `german_learnable` | true / false | the ad accepts willingness to learn German |
| `share_german_words` | number | share of German among common function words in the text ("und", "der" … vs. "the", "and" …) |
| `ad_language` | category | `German` if `share_german_words` ≥ 0.5, otherwise `English` |
| `lang_lingua` | category | ad language from a second, independent method (lingua); used only as a check |

**Hedges.** A skill counts as nice-to-have when every mention of it is in a text unit
with a hedge word ("idealerweise", "wünschenswert", "von Vorteil", "ein Plus", "nice to
have", "preferred", "a plus" …) or below a heading that hedges the whole section
("Nice to have:", "Von Vorteil:"). A text unit is a line, a bullet point or a sentence.

---

## 4. Controlled vocabularies

### Role

Assigned from the job title. The first matching rule wins, in this order:

| Value | Matches titles with, for example |
|---|---|
| `Data Scientist` | data scientist, Datenwissenschaftler, applied scientist, decision scientist |
| `Data Engineer` | data engineer, analytics engineer, ETL, data platform, data architect, Databricks, data pipeline; or a data word plus an engineering word |
| `ML / AI Engineer` | machine learning, ML, MLOps, deep learning, computer vision, LLM, NLP; or AI / KI / GenAI |
| `BI / Analytics` | BI, business intelligence, Power BI, SAP BW, data warehouse, Tableau, Qlik, Looker |
| `Data Analyst` | analyst, Analyse, statistics, data mining |
| `Other data role` | passed the data-role rule, but no rule above matches |

### Seniority

From the title. `senior` (senior, lead, principal, staff, head of, Leiter …), `junior`
(junior, Einsteiger, trainee, graduate, Absolvent, entry …), `not stated`. The rule also
has a value `junior and senior` for titles with both words, e.g. "(Junior/Senior) Data
Analyst"; it does not occur in the current data (1,258 not stated, 434 senior, 76 junior).

### Experience level

| Value | Definition |
|---|---|
| `1-2` | lowest stated requirement is 1–2 years |
| `3-4` | 3–4 years |
| `5+` | 5 years or more |
| `several years (no number)` | "mehrjährige Erfahrung", "several years" … without a number |
| `not stated` | no experience requirement found |

### German level

The highest requirement found in the sentences that mention German, in this order:
`CEFR C1/C2`, `CEFR B1/B2`, `fluent / native`, `very good`, `basic`, `good`,
`mentioned, no level`, `not mentioned`.

"Fluent or higher" in the app tables means `CEFR C1/C2` or `fluent / native`.

---

## 5. Skill dictionary

46 standard names. Each name stands for all the spellings that employers use, in German
and English (e.g. `Power BI` = "Power BI", "Power-BI", "PowerBI"; `Machine learning` =
"machine learning", "maschinelles Lernen", "ML"). The exact patterns are in
`notebooks/03_extraction.ipynb`, section "Skill dictionary".

| Group | Skills |
|---|---|
| Programming languages | Python, SQL, R, Java, JavaScript / TypeScript, Scala, C++, C#, SAS, MATLAB, VBA |
| Data engineering | Spark, Kafka, Airflow, dbt, ETL / ELT, Data warehouse, Data modelling, Snowflake, Databricks, NoSQL |
| Cloud and DevOps | AWS, Azure, Google Cloud, Docker, Kubernetes, Terraform, Git, Linux |
| BI and reporting | Power BI, Tableau, Qlik, Excel, DAX / Power Query, SAP |
| Machine learning and AI | Machine learning, Deep learning, NLP, Computer vision, LLM / GenAI, scikit-learn, TensorFlow, PyTorch, pandas, Statistics |
| Ways of working | Agile / Scrum |

Validation: 108 of 110 spot-checked hits were correct.

---

## 6. Codebook for the hand labels

Used for `label_sample.csv` (100 ads) and `label_sample_second.csv` (30 ads). The
label is decided by the **tasks in the ad text**, not by the title or the official
occupation.

| Label | Definition |
|---|---|
| `core` | working with data is the main task of the job |
| `adjacent` | data skills are required, but the job is about something else; in practice a short list of job types: teaching, database administration, data quality and governance |
| `other` | not a data role |
| `unsure` | `1` if the annotator hesitated |

**Known issue.** Two annotators agreed only fairly (Cohen's kappa 0.37). Most
disagreements came from the definition of `adjacent`: "data skills are required" can be
read as enough on its own, which makes the boundary to `other` unclear. A sharper
definition is listed as future work.

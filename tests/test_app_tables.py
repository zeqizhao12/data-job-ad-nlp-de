"""Checks for the two aggregated tables the web app reads (app/data/).

They catch a change in the notebooks that would silently break the app or
produce inconsistent numbers. Run with:  uv run --with pytest pytest
"""

from pathlib import Path

import pandas as pd
import pytest

DATA_DIR = Path(__file__).resolve().parent.parent / "app" / "data"

ROLES = {"BI / Analytics", "Data Analyst", "Data Engineer", "Data Scientist",
         "ML / AI Engineer", "Other data role"}
N_SKILLS = 46
N_ADS_TOTAL = 1_768
ROUNDING = 0.0015  # shares are rounded to three decimals

SKILL_SHARES = ["share_mentioned", "share_required", "share_nice"]
BARRIER_SHARES = ["newcomer_friendly", "junior_title", "years_3_plus", "degree", "alt_path",
                  "german_fluent", "german_not_mentioned", "english_ad"]


@pytest.fixture(scope="module")
def skills():
    return pd.read_csv(DATA_DIR / "role_skills.csv")


@pytest.fixture(scope="module")
def barriers():
    return pd.read_csv(DATA_DIR / "role_barriers.csv")


# --- structure -----------------------------------------------------------------

def test_skills_columns(skills):
    assert list(skills.columns) == ["role", "skill", "n_ads", *SKILL_SHARES]


def test_barriers_columns(barriers):
    assert list(barriers.columns) == ["role", "n_ads", *BARRIER_SHARES]


def test_no_missing_values(skills, barriers):
    assert not skills.isna().any().any()
    assert not barriers.isna().any().any()


def test_roles(skills, barriers):
    assert set(skills["role"]) == ROLES
    assert set(barriers["role"]) == ROLES
    assert barriers["role"].is_unique


def test_one_row_per_role_and_skill(skills):
    assert skills["skill"].nunique() == N_SKILLS
    assert not skills.duplicated(["role", "skill"]).any()
    assert len(skills) == len(ROLES) * N_SKILLS


# --- values --------------------------------------------------------------------

@pytest.mark.parametrize("col", SKILL_SHARES)
def test_skill_shares_between_0_and_1(skills, col):
    assert skills[col].between(0, 1).all()


@pytest.mark.parametrize("col", BARRIER_SHARES)
def test_barrier_shares_between_0_and_1(barriers, col):
    assert barriers[col].between(0, 1).all()


def test_n_ads_positive(skills, barriers):
    assert (skills["n_ads"] > 0).all()
    assert (barriers["n_ads"] > 0).all()


# --- consistency between and within the tables ----------------------------------

def test_total_number_of_ads(barriers):
    assert barriers["n_ads"].sum() == N_ADS_TOTAL


def test_same_n_ads_in_both_tables(skills, barriers):
    per_role = skills.groupby("role")["n_ads"].agg(["min", "max"])
    assert (per_role["min"] == per_role["max"]).all(), "n_ads differs within a role"
    merged = per_role.join(barriers.set_index("role")["n_ads"])
    assert (merged["min"] == merged["n_ads"]).all(), "n_ads differs between the tables"


def test_required_and_nice_within_mentioned(skills):
    """A skill cannot be required or nice-to-have in more ads than mention it."""
    excess = skills["share_required"] + skills["share_nice"] - skills["share_mentioned"]
    assert (excess <= ROUNDING).all()


def test_newcomer_includes_junior_titles(barriers):
    """Every ad with a junior title counts as newcomer-friendly."""
    assert (barriers["newcomer_friendly"] >= barriers["junior_title"] - ROUNDING).all()


def test_german_categories_exclude_each_other(barriers):
    """'Fluent or higher' and 'not mentioned' cannot overlap."""
    assert (barriers["german_fluent"] + barriers["german_not_mentioned"] <= 1 + ROUNDING).all()

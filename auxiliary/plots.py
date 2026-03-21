"""Auxiliary functions for plotting which are used in the main notebook."""

import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from statsmodels.api import WLS, add_constant
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick


def plot_figure4(df):
    """
    Replicates Figure 4 from Kleiner & Xu (2025).
    Bar charts of average monthly occupational switching 
    rates for licensed vs non-licensed workers across 
    four transition types. Uses monthly switching 
    variables filtered to appropriate mish values.
    """
    df = df.copy()
    df["mish_num"] = df["mish"].astype(str).str.extract(r"(\d+)").astype(float)

    panels = [
        ("switchers2", "licensed_3", [3], "A. Switch In"),
        ("switchers",  "licensed_3", [2], "B. Switch Out"),
        ("switchout",  "licensed_3", [2], "C. J2N"),
        ("switchin",   "licensed_3", [3], "D. N2J"),
    ]

    fig, axes = plt.subplots(1, 4, figsize=(12, 4), sharey=False)

    for ax, (var, lic_var, mish_vals, title) in zip(axes, panels):
        sub = df[df["mish_num"].isin(mish_vals)].dropna(
            subset=[var, lic_var]
        )
        means = sub.groupby(lic_var)[var].mean()

        values = [means.get(0.0, 0), means.get(1.0, 0)]
        ax.bar(["Not-Licensed", "Licensed"], values,
               color=["black", "blue"], width=0.5)

        overall_mean = sub[var].mean()
        ax.axhline(y=overall_mean, color="black",
                   linestyle="-.", linewidth=0.8)

        ax.set_title(title, fontsize=10)
        ax.set_ylabel("Switching Rate" if title == "A. Switch In" else "")
        ax.set_ylim(0, max(values) * 1.3)
        ax.tick_params(axis="x", labelsize=8)

    fig.suptitle("Figure 4: Average Occupational Switching Rates",
                 fontsize=12, y=1.02)
    plt.tight_layout()
    plt.show()

def plot_figure6(df):
    """
    Replicates Figure 6 from Kleiner & Xu (2025).
    Bar chart of average weekly wages for licensed
    vs non-licensed workers.
    """
    fig, ax = plt.subplots(figsize=(4, 5))

    means = (
        df.dropna(subset=["weeklyinc", "licensed"])
        .groupby("licensed")["weeklyinc"]
        .mean()
    )

    values = [means.get(0, 0), means.get(1, 0)]
    ax.bar(["Not-Licensed", "Licensed"], values, color=["black", "gray"], width=0.5)

    # Add dashed line at licensed mean
    ax.axhline(y=values[1], color="gray", linestyle="--", linewidth=0.8)

    ax.set_ylabel("Wage (in 2000 dollars)")
    ax.set_title("Figure 6: Average Weekly Wages")
    ax.set_ylim(0, max(values) * 1.3)

    plt.tight_layout()
    plt.show()


def plot_figure7(df):
    """
    Replicates Figure 7 from Kleiner & Xu (2025).
    Average weekly wages by age for licensed vs
    non-licensed workers.
    """
    # Extract numeric age from Stata categorical
    df = df.copy()
    df["age_num"] = df["age"].astype(str).str.extract(r"(\d+)").astype(float)

    age_wages = (
        df.dropna(subset=["weeklyinc", "licensed", "age_num"])
        .groupby(["age_num", "licensed"])["weeklyinc"]
        .mean()
        .reset_index()
    )

    licensed = age_wages[age_wages["licensed"] == 1]
    not_licensed = age_wages[age_wages["licensed"] == 0]

    fig, ax = plt.subplots(figsize=(7, 5))

    ax.plot(
        not_licensed["age_num"],
        not_licensed["weeklyinc"],
        color="black",
        linestyle="--",
        label="Not-Licensed",
    )
    ax.plot(
        licensed["age_num"],
        licensed["weeklyinc"],
        color="black",
        linestyle="-",
        label="Licensed",
    )

    ax.set_xlabel("Age")
    ax.set_ylabel("Wages in 2000 dollars")
    ax.set_title("Figure 7: Average Weekly Wage Differences by Age")
    ax.legend()

def plot_figure9(df):
    """
    Replicates Figure 9 from Kleiner & Xu (2025).
    Switching-in rates for each universally licensed
    occupation vs average for non-licensed occupations.
    Uses monthly switchers2 variable filtered to mish 3.
    """
    d = df.copy()
    d["mish_num"] = d["mish"].astype(str).str.extract(r"(\d+)").astype(float)
    d_mish = d[d["mish_num"].isin([3])]

    l_cols = [
        "l_accountant", "l_architect", "l_barber", "l_chiropractor",
        "l_cosmetologist", "l_dentalhygienist", "l_dentists", "l_funeraldirector",
        "l_insurance", "l_lawyers", "l_med_manager", "l_nurse", "l_occtherapy",
        "l_optometrist", "l_pestcontrol", "l_pharmacist", "l_phytherapy",
        "l_phyassist", "l_physician", "l_psych", "l_realestate", "l_counselor",
        "l_socialw", "l_truck", "l_vet", "l_teacher"
    ]

    labels = [
        "Accountant", "Architect", "Barber", "Chiropractor",
        "Cosmetologist", "Dental Hyg.", "Dentist", "Funeral Dir.",
        "Insurance", "Lawyer", "Med. Manager", "Nurse", "Occ. Therapist",
        "Optometrist", "Pest Control", "Pharmacist", "Phy. Therapist",
        "Phy. Assistant", "Physician", "Psychologist", "Real Estate",
        "Counselor", "Social Worker", "Truck Driver", "Veterinarian", "Teacher"
    ]

    # Switching-in rate for each licensed occupation
    rates = []
    for col in l_cols:
        subset = d_mish[d_mish[col] == 1].dropna(subset=["switchers2"])
        rates.append(subset["switchers2"].mean())

    # Average switching-in rate for non-licensed occupations
    not_licensed_rate = d_mish[
        d_mish["licensed_3"] == 0
    ].dropna(subset=["switchers2"])["switchers2"].mean()

    fig, ax = plt.subplots(figsize=(14, 5))

    x = range(len(l_cols))
    ax.bar(x, rates, color="lightgray", width=0.6, label="Licensed")
    ax.bar(-1, not_licensed_rate, color="black", width=0.6, label="Not-Licensed")

    ax.axhline(y=not_licensed_rate, color="black", linestyle="--", linewidth=0.8)

    ax.set_xticks(list(range(-1, len(l_cols))))
    ax.set_xticklabels(["Not-\nLicensed"] + labels, rotation=90, fontsize=7)
    ax.set_ylabel("Switching Rate")
    ax.set_title("Figure 9: Average Switching-In Rate by Occupation")
    ax.legend()

    plt.tight_layout()
    plt.show()

def plot_figure10(df):
    """
    Replicates Figure 10 from Kleiner & Xu (2025).
    Switching-out rates for each universally licensed
    occupation vs average for non-licensed occupations.
    Uses monthly switchers variable filtered to mish 2.
    """
    d = df.copy()
    d["mish_num"] = d["mish"].astype(str).str.extract(r"(\d+)").astype(float)
    d_mish = d[d["mish_num"].isin([2])]

    l_cols = [
        "l_accountant", "l_architect", "l_barber", "l_chiropractor",
        "l_cosmetologist", "l_dentalhygienist", "l_dentists", "l_funeraldirector",
        "l_insurance", "l_lawyers", "l_med_manager", "l_nurse", "l_occtherapy",
        "l_optometrist", "l_pestcontrol", "l_pharmacist", "l_phytherapy",
        "l_phyassist", "l_physician", "l_psych", "l_realestate", "l_counselor",
        "l_socialw", "l_truck", "l_vet", "l_teacher"
    ]

    labels = [
        "Accountant", "Architect", "Barber", "Chiropractor",
        "Cosmetologist", "Dental Hyg.", "Dentist", "Funeral Dir.",
        "Insurance", "Lawyer", "Med. Manager", "Nurse", "Occ. Therapist",
        "Optometrist", "Pest Control", "Pharmacist", "Phy. Therapist",
        "Phy. Assistant", "Physician", "Psychologist", "Real Estate",
        "Counselor", "Social Worker", "Truck Driver", "Veterinarian", "Teacher"
    ]

    # Switching-out rate for each licensed occupation
    rates = []
    for col in l_cols:
        subset = d_mish[d_mish[col] == 1].dropna(subset=["switchers"])
        rates.append(subset["switchers"].mean())

    # Average switching-out rate for non-licensed occupations
    not_licensed_rate = d_mish[
        d_mish["licensed_3"] == 0
    ].dropna(subset=["switchers"])["switchers"].mean()

    fig, ax = plt.subplots(figsize=(14, 5))

    x = range(len(l_cols))
    ax.bar(x, rates, color="lightgray", width=0.6, label="Licensed")
    ax.bar(-1, not_licensed_rate, color="black", width=0.6, label="Not-Licensed")

    ax.axhline(y=not_licensed_rate, color="black", linestyle="--", linewidth=0.8)

    ax.set_xticks(list(range(-1, len(l_cols))))
    ax.set_xticklabels(["Not-\nLicensed"] + labels, rotation=90, fontsize=7)
    ax.set_ylabel("Switching Rate")
    ax.set_title("Figure 10: Average Switching-Out Rate by Occupation")
    ax.legend()

    plt.tight_layout()
    plt.show()
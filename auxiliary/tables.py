import pandas as pd
import numpy as np
from linearmodels.iv.absorbing import AbsorbingLS

def format_table4(results_dict):
    """
    Formats regression results into Table 4.
    Takes a dict of {label: result} from AbsorbingLS.
    """
    rows = ["licensed", "age_num", "female", "white",
            "college", "married", "union_d", "logincome"]
    row_labels = ["Licensed", "Age", "Female", "White",
                  "College", "Married", "Union", "Log income"]

    table_data = {}
    for label, res in results_dict.items():
        col = []
        for var in rows:
            coef = res.params.get(var, np.nan)
            se   = res.std_errors.get(var, np.nan)
            pval = res.pvalues.get(var, np.nan)

            stars = ""
            if pval < 0.01:
                stars = "**"
            elif pval < 0.05:
                stars = "*"
            elif pval < 0.10:
                stars = "+"

            col.append(f"{coef:.3f}{stars}")
            col.append(f"({se:.3f})")

        col.append(f"{int(res.nobs):,}")
        col.append(f"{res.rsquared:.3f}")
        col.append("Yes")

        table_data[label] = col

    index = []
    for lab in row_labels:
        index.append(lab)
        index.append("")
    index += ["Observations", "R²", "Fixed Effects"]

    return pd.DataFrame(table_data, index=index)


def create_table5_partial(df):
    """
    Replicates column 4 of Table 5 from Kleiner & Xu (2025).
    w(New Hires) — log wage level for workers entering
    from nonemployment. Columns 1-3 require incomediff
    which cannot be constructed from the cleaned dataset.
    See Appendix A.1 for full explanation.
    """
    from linearmodels.iv.absorbing import AbsorbingLS

    # --- Recode variables ---
    d = df.copy()
    d["age_num"]  = d["age"].astype(str).str.extract(r"(\d+)").astype(float)
    d["female"]   = (d["sex"].astype(str).str.contains("2. female")).astype(float)
    d["white"]    = (d["race"] == 1).astype(float)
    d["college"]  = (d["edu"] == 1).astype(float)

    # No union or logincome controls for new hires per the paper
    controls = ["licensed", "age_num", "female", "white",
                "college", "married"]

    # Sample: workers who switched in from nonemployment
    sub = d[d["switchin_yr"] == 1].dropna(
        subset=["logincome"] + controls
    ).reset_index(drop=True)

    absorb_df = pd.DataFrame({
        "occ_fe"  : pd.Categorical(sub["occ2010"].astype(str)).codes,
        "state_fe": pd.Categorical(sub["statefip"].astype(str)).codes,
        "year_fe" : pd.Categorical(sub["year"].astype(str)).codes,
        "month_fe": pd.Categorical(sub["month"].astype(str)).codes,
    })

    cluster = pd.Categorical(
        sub["occ2010"].astype(str) + "_" + sub["statefip"].astype(str)
    )

    model = AbsorbingLS(
        dependent=sub["logincome"].astype(float),
        exog=sub[controls].astype(float),
        absorb=absorb_df,
    )

    res = model.fit(cov_type="clustered", clusters=cluster)

    # --- Format table ---
    rows = ["licensed", "age_num", "female", "white",
            "college", "married"]
    row_labels = ["Licensed", "Age", "Female", "White",
                  "College", "Married"]

    col = []
    for var in rows:
        coef = res.params.get(var, np.nan)
        se   = res.std_errors.get(var, np.nan)
        pval = res.pvalues.get(var, np.nan)

        stars = ""
        if pval < 0.01:
            stars = "**"
        elif pval < 0.05:
            stars = "*"
        elif pval < 0.10:
            stars = "+"

        col.append(f"{coef:.3f}{stars}")
        col.append(f"({se:.3f})")

    col.append(f"{int(res.nobs):,}")
    col.append(f"{res.rsquared:.3f}")
    col.append("Yes")

    index = []
    for lab in row_labels:
        index.append(lab)
        index.append("")
    index += ["Observations", "R²", "Fixed Effects"]

    return pd.DataFrame({"w(New Hires)": col}, index=index)

def format_table6(ols_results, iv1_results, iv2_results):
    """
    Formats Table 6 from Kleiner & Xu (2025).
    Shows licensed coefficient only across three
    estimators: OLS, IV1, IV2 for five switching specs.
    """
    table_data = {}

    for label in ols_results.keys():
        col = []

        for res in [ols_results[label], iv1_results[label], iv2_results[label]]:
            coef = res.params.get("licensed", np.nan)
            se   = res.std_errors.get("licensed", np.nan)
            pval = res.pvalues.get("licensed", np.nan)

            stars = ""
            if pval < 0.01:
                stars = "**"
            elif pval < 0.05:
                stars = "*"
            elif pval < 0.10:
                stars = "+"

            col.append(f"{coef:.3f}{stars}")
            col.append(f"({se:.3f})")

        col.append(f"{int(ols_results[label].nobs):,}")

        table_data[label] = col

    index = [
        "OLS", "",
        "IV1", "",
        "IV2", "",
        "Observations"
    ]

    return pd.DataFrame(table_data, index=index)

def create_table6(df):
    """
    Replicates Table 6 from Kleiner & Xu (2025).
    OLS versus IV switching rate regressions.
    Constructs instruments internally and returns
    a formatted DataFrame showing the licensed
    coefficient for OLS, IV1, and IV2 across
    five switching specifications.
    """
    from linearmodels.iv.absorbing import AbsorbingLS
    from linearmodels.iv import IV2SLS

    # --- Recode variables ---
    d = df.copy()
    d["age_num"]  = d["age"].astype(str).str.extract(r"(\d+)").astype(float)
    d["female"]   = (d["sex"].astype(str).str.contains("2. female")).astype(float)
    d["white"]    = (d["race"] == 1).astype(float)
    d["college"]  = (d["edu"] == 1).astype(float)
    d["union_d"]  = d["union"].astype(str).str.contains(
        "member|covered", case=False
    ).astype(float)

    controls = ["licensed", "age_num", "female", "white",
                "college", "married", "union_d", "logincome"]

    # --- Construct instruments ---
    d_iv = df.dropna(subset=["licensed", "occ2010", "statefip"]).copy()

    cell_share = (
        d_iv.groupby(["occ2010", "statefip"])["licensed"]
        .mean()
        .reset_index()
        .rename(columns={"licensed": "raw_share"})
    )

    d_iv = d_iv.merge(cell_share, on=["occ2010", "statefip"], how="left")

    occ_mean   = d_iv.groupby("occ2010")["raw_share"].transform("mean")
    state_mean = d_iv.groupby("statefip")["raw_share"].transform("mean")
    grand_mean = d_iv["raw_share"].mean()

    d_iv["resid_share"] = d_iv["raw_share"] - occ_mean - state_mean + grand_mean
    std_resid = d_iv["resid_share"].std()
    d_iv["iv2"] = (d_iv["resid_share"].abs() > std_resid).astype(float)

    # --- Merge instruments onto d ---
    d_iv2 = d.merge(
        d_iv[["occ2010", "statefip", "resid_share", "iv2"]].drop_duplicates(
            subset=["occ2010", "statefip"]
        ),
        on=["occ2010", "statefip"],
        how="left"
    )

    # --- Helper functions ---
    def run_absorbing(d, depvar, controls):
        sub = d.dropna(subset=[depvar] + controls).reset_index(drop=True)
        absorb_df = pd.DataFrame({
            "occ_fe"  : pd.Categorical(sub["occ2010"].astype(str)).codes,
            "state_fe": pd.Categorical(sub["statefip"].astype(str)).codes,
            "year_fe" : pd.Categorical(sub["year"].astype(str)).codes,
            "month_fe": pd.Categorical(sub["month"].astype(str)).codes,
        })
        cluster = pd.Categorical(
            sub["occ2010"].astype(str) + "_" + sub["statefip"].astype(str)
        )
        model = AbsorbingLS(
            dependent=sub[depvar].astype(float),
            exog=sub[controls].astype(float),
            absorb=absorb_df,
        )
        return model.fit(cov_type="clustered", clusters=cluster)

    def within_transform(df, vars, groups):
        df = df.copy()
        for var in vars:
            for g in groups:
                df[var] = df[var] - df.groupby(g)[var].transform("mean")
        return df

    def run_iv(d, depvar, controls, instrument):
        vars_to_demean = [depvar, instrument] + controls
        groups = ["occ2010", "statefip", "year", "month"]
        sub = d.dropna(
            subset=[depvar] + controls + [instrument]
        ).reset_index(drop=True)
        sub_dm = within_transform(sub, vars_to_demean, groups)
        cluster = pd.Categorical(
            sub["occ2010"].astype(str) + "_" + sub["statefip"].astype(str)
        )
        model = IV2SLS(
            dependent=sub_dm[depvar].astype(float),
            exog=sub_dm[[c for c in controls if c != "licensed"]].astype(float),
            endog=sub_dm[["licensed"]].astype(float),
            instruments=sub_dm[[instrument]].astype(float),
        )
        return model.fit(cov_type="clustered", clusters=cluster)

    # --- Run OLS regressions ---
    specs = [
        ("switchin_yr",    "Switch In"),
        ("switchout_yr",   "Switch Out"),
        ("switchers2_yr",  "J2N"),
        ("switchin_fn_yr", "N2J"),
        ("switchin_fj_yr", "J2J vs N2J"),
    ]

    ols_results = {}
    for depvar, label in specs:
        ols_results[label] = run_absorbing(d, depvar, controls)

    # --- Run IV regressions ---
    iv1_results = {}
    iv2_results = {}
    for depvar, label in specs:
        iv1_results[label] = run_iv(d_iv2, depvar, controls, "resid_share")
        iv2_results[label] = run_iv(d_iv2, depvar, controls, "iv2")

    # --- Format table ---
    def fmt(res, var):
        coef = res.params.get(var, np.nan)
        se   = res.std_errors.get(var, np.nan)
        pval = res.pvalues.get(var, np.nan)
        stars = ""
        if pval < 0.01:
            stars = "**"
        elif pval < 0.05:
            stars = "*"
        elif pval < 0.10:
            stars = "+"
        return f"{coef:.3f}{stars}", f"({se:.3f})"

    table_data = {}
    for _, label in specs:
        col = []
        for res in [ols_results[label], iv1_results[label], iv2_results[label]]:
            coef_str, se_str = fmt(res, "licensed")
            col.append(coef_str)
            col.append(se_str)
        col.append(f"{int(ols_results[label].nobs):,}")
        table_data[label] = col
    index = [
        "OLS", "",
        "IV1", "",
        "IV2", "",
        "Observations"
    ]
    return pd.DataFrame(table_data, index=index)


def create_table8(df):
    """
    Replicates Table 8 from Kleiner & Xu (2025).
    Heterogeneous licensing effects across six
    occupation groups. Runs weighted OLS regressions
    separately for each group and returns a formatted
    DataFrame showing the licensed_3 coefficient
    across five switching specifications.
    """
    from linearmodels.iv.absorbing import AbsorbingLS

    # --- Recode variables ---
    d = df.copy()
    d["age_num"]   = d["age"].astype(str).str.extract(r"(\d+)").astype(float)
    d["female"]    = (d["sex"].astype(str).str.contains("2. female")).astype(float)
    d["white"]     = (d["race"] == 1).astype(float)
    d["college"]   = (d["edu"] == 1).astype(float)
    d["union_d"]   = d["union"].astype(str).str.contains(
        "member|covered", case=False
    ).astype(float)
    d["occ_group"] = d["occdd_6"].astype(str).str.extract(r"(\d+)").astype(float)

    controls = ["licensed_3", "age_num", "female", "white",
                "college", "married", "union_d", "logincome"]

    specs = [
        ("switchers_yr",   "J2J Switch Out"),
        ("switchout_yr",   "J2N"),
        ("switchin_yr",    "N2J"),
        ("switchers2_yr",  "J2J Switch In"),
        ("switchin_fj_yr", "J2J vs N2J"),
    ]

    occ_groups = {
        1: "Mgr. & Prof.",
        2: "Tech. & Sales",
        3: "Service",
        4: "Farming",
        5: "Precision Prod.",
        6: "Operators",
    }

    # --- Helper ---
    def run_reg(sub, depvar, controls):
        absorb_df = pd.DataFrame({
            "occ_fe"  : pd.Categorical(sub["occ2010"].astype(str)).codes,
            "state_fe": pd.Categorical(sub["statefip"].astype(str)).codes,
            "year_fe" : pd.Categorical(sub["year"].astype(str)).codes,
            "month_fe": pd.Categorical(sub["month"].astype(str)).codes,
        })
        cluster = pd.Categorical(
            sub["occ2010"].astype(str) + "_" + sub["statefip"].astype(str)
        )
        model = AbsorbingLS(
            dependent=sub[depvar].astype(float),
            exog=sub[controls].astype(float),
            absorb=absorb_df,
            weights=sub["wtfinl"].astype(float),
        )
        return model.fit(cov_type="clustered", clusters=cluster)

    # --- Run regressions by occupation group ---
    results = {}

    for grp_num, grp_label in occ_groups.items():
        grp_results = {}
        d_grp = d[d["occ_group"] == grp_num].copy()

        for depvar, spec_label in specs:
            sub = d_grp.dropna(
                subset=[depvar] + controls + ["wtfinl"]
            ).reset_index(drop=True)

            if sub.shape[0] < 100:
                grp_results[spec_label] = None
                continue

            try:
                res = run_reg(sub, depvar, controls)
                grp_results[spec_label] = res
            except Exception:
                grp_results[spec_label] = None

        results[grp_label] = grp_results

    # --- Format table ---
    def fmt(res, var):
        if res is None:
            return "—", ""
        coef = res.params.get(var, np.nan)
        se   = res.std_errors.get(var, np.nan)
        pval = res.pvalues.get(var, np.nan)
        stars = ""
        if pval < 0.01:
            stars = "**"
        elif pval < 0.05:
            stars = "*"
        elif pval < 0.10:
            stars = "+"
        return f"{coef:.3f}{stars}", f"({se:.3f})"

    spec_labels = [s[1] for s in specs]
    grp_labels  = list(occ_groups.values())

    table_data = {}
    for grp_label in grp_labels:
        col = []
        for spec_label in spec_labels:
            res = results[grp_label][spec_label]
            coef_str, se_str = fmt(res, "licensed_3")
            col.append(coef_str)
            col.append(se_str)
        table_data[grp_label] = col

    index = []
    for spec_label in spec_labels:
        index.append(spec_label)
        index.append("")

    return pd.DataFrame(table_data, index=index)


def create_table9(df):
    """
    Replicates Table 9 from Kleiner & Xu (2025).
    Parameter stability and treatment effect bounds
    following Oster (2019) for five switching
    specifications. Shows progressive control
    inclusion and Oster bounds under Rmax = R2 * 1.3.
    """
    from linearmodels.iv.absorbing import AbsorbingLS
    import statsmodels.formula.api as smf

    # --- Recode variables ---
    d = df.copy()
    d["age_num"]  = d["age"].astype(str).str.extract(r"(\d+)").astype(float)
    d["female"]   = (d["sex"].astype(str).str.contains("2. female")).astype(float)
    d["white"]    = (d["race"] == 1).astype(float)
    d["college"]  = (d["edu"] == 1).astype(float)
    d["union_d"]  = d["union"].astype(str).str.contains(
        "member|covered", case=False
    ).astype(float)

    controls_full = ["licensed_3", "age_num", "female", "white",
                     "college", "married", "union_d", "logincome"]
    controls_demo = ["age_num", "female", "white", "college",
                     "married", "union_d", "logincome"]

    specs = [
        ("switchers_yr",   "Switch Out"),
        ("switchers2_yr",  "Switch In"),
        ("switchout_yr",   "J2N"),
        ("switchin_yr",    "N2J"),
        ("switchin_fj_yr", "J2J vs N2J"),
    ]

    # --- Helper: run three progressive models ---
    def run_three_models(d, depvar, controls_full, controls_demo):

        sub = d.dropna(
            subset=[depvar] + controls_full + ["wtfinl"]
        ).reset_index(drop=True)

        cluster_var = sub["occ2010"].astype(str) + "_" + sub["statefip"].astype(str)

        # Model 1: licensed_3 only
        m1 = smf.wls(f"{depvar} ~ licensed_3",
                     data=sub, weights=sub["wtfinl"]).fit(
            cov_type="cluster",
            cov_kwds={"groups": cluster_var}
        )

        # Model 2: demographic controls, no fixed effects
        demo_formula = " + ".join(controls_demo)
        m2 = smf.wls(f"{depvar} ~ licensed_3 + {demo_formula}",
                     data=sub, weights=sub["wtfinl"]).fit(
            cov_type="cluster",
            cov_kwds={"groups": cluster_var}
        )

        # Model 3: full model with fixed effects
        absorb_df = pd.DataFrame({
            "occ_fe"  : pd.Categorical(sub["occ2010"].astype(str)).codes,
            "state_fe": pd.Categorical(sub["statefip"].astype(str)).codes,
            "year_fe" : pd.Categorical(sub["year"].astype(str)).codes,
            "month_fe": pd.Categorical(sub["month"].astype(str)).codes,
        })
        cluster = pd.Categorical(cluster_var)

        m3 = AbsorbingLS(
            dependent=sub[depvar].astype(float),
            exog=sub[controls_full].astype(float),
            absorb=absorb_df,
            weights=sub["wtfinl"].astype(float),
        ).fit(cov_type="clustered", clusters=cluster)

        return m1, m2, m3, sub.shape[0]

    # --- Helper: compute Oster bounds ---
    def oster_bounds(m2, m3):
        beta_dot  = m2.params["licensed_3"]
        beta_hat  = m3.params["licensed_3"]
        r2_dot    = m2.rsquared
        r2_tilde  = m3.rsquared
        r2_max    = r2_tilde * 1.3

        beta_bound = (
            beta_hat -
            (beta_hat - beta_dot) *
            (r2_max - r2_tilde) / (r2_tilde - r2_dot)
        )

        delta = (
            (beta_hat / (beta_hat - beta_dot)) *
            ((r2_tilde - r2_dot) / (r2_max - r2_tilde))
        )

        return beta_bound, delta, r2_tilde, r2_max

    # --- Format helper ---
    def fmt(coef, se=None, pval=None):
        if se is None:
            return f"{coef:.3f}"
        stars = ""
        if pval < 0.01:
            stars = "**"
        elif pval < 0.05:
            stars = "*"
        elif pval < 0.10:
            stars = "+"
        return f"{coef:.3f}{stars}", f"({se:.3f})"

    # --- Run all specs ---
    table_data = {}

    for depvar, label in specs:
        m1, m2, m3, nobs = run_three_models(
            d, depvar, controls_full, controls_demo
        )
        beta_bound, delta, r2_tilde, r2_max = oster_bounds(m2, m3)

        col = []

        # Row 1: no controls
        c, s = fmt(m1.params["licensed_3"],
                   m1.bse["licensed_3"],
                   m1.pvalues["licensed_3"])
        col.append(c)
        col.append(s)

        # Row 2: demographic controls
        c, s = fmt(m2.params["licensed_3"],
                   m2.bse["licensed_3"],
                   m2.pvalues["licensed_3"])
        col.append(c)
        col.append(s)

        # Row 3: full model with fixed effects
        c, s = fmt(m3.params["licensed_3"],
                   m3.std_errors["licensed_3"],
                   m3.pvalues["licensed_3"])
        col.append(c)
        col.append(s)

        # Oster bounds
        col.append(f"({beta_bound:.3f}, {m3.params['licensed_3']:.3f})")
        col.append(f"{delta:.2f}")
        col.append(f"{r2_tilde:.2f}")
        col.append(f"{r2_max:.2f}")
        col.append(f"{nobs:,}")

        table_data[label] = col

    index = [
        "No controls", "",
        "Demo. controls", "",
        "Full model", "",
        "β bounds",
        "δ",
        "R²",
        "Rmax",
        "Observations",
    ]

    return pd.DataFrame(table_data, index=index)


def create_table10(df):
    """
    Replicates Table 10 from Kleiner & Xu (2025).
    Parameter stability and treatment effect bounds
    for wage growth specifications following Oster (2019).
    Only the new hires column is replicable from the
    cleaned dataset. Columns 1-3 require incomediff
    which cannot be constructed from allmonth_analysis.dta.
    See notebook for full explanation.
    """
    from linearmodels.iv.absorbing import AbsorbingLS
    import statsmodels.formula.api as smf

    # --- Recode variables ---
    d = df.copy()
    d["age_num"]  = d["age"].astype(str).str.extract(r"(\d+)").astype(float)
    d["female"]   = (d["sex"].astype(str).str.contains("2. female")).astype(float)
    d["white"]    = (d["race"] == 1).astype(float)
    d["college"]  = (d["edu"] == 1).astype(float)

    # New hires spec uses no union or logincome controls
    controls_full = ["licensed_3", "age_num", "female", "white",
                     "college", "married"]
    controls_demo = ["age_num", "female", "white", "college", "married"]

    # Sample: workers entering from nonemployment
    sub = d[d["switchin_yr"] == 1].dropna(
        subset=["logincome"] + controls_full + ["wtfinl"]
    ).reset_index(drop=True)

    cluster_var = sub["occ2010"].astype(str) + "_" + sub["statefip"].astype(str)

    # --- Model 1: licensed_3 only ---
    m1 = smf.wls("logincome ~ licensed_3",
                 data=sub, weights=sub["wtfinl"]).fit(
        cov_type="cluster",
        cov_kwds={"groups": cluster_var}
    )

    # --- Model 2: demographic controls, no fixed effects ---
    demo_formula = " + ".join(controls_demo)
    m2 = smf.wls(f"logincome ~ licensed_3 + {demo_formula}",
                 data=sub, weights=sub["wtfinl"]).fit(
        cov_type="cluster",
        cov_kwds={"groups": cluster_var}
    )

    # --- Model 3: full model with fixed effects ---
    absorb_df = pd.DataFrame({
        "occ_fe"  : pd.Categorical(sub["occ2010"].astype(str)).codes,
        "state_fe": pd.Categorical(sub["statefip"].astype(str)).codes,
        "year_fe" : pd.Categorical(sub["year"].astype(str)).codes,
        "month_fe": pd.Categorical(sub["month"].astype(str)).codes,
    })
    cluster = pd.Categorical(cluster_var)

    m3 = AbsorbingLS(
        dependent=sub["logincome"].astype(float),
        exog=sub[controls_full].astype(float),
        absorb=absorb_df,
        weights=sub["wtfinl"].astype(float),
    ).fit(cov_type="clustered", clusters=cluster)

    # --- Oster bounds ---
    beta_dot  = m2.params["licensed_3"]
    beta_hat  = m3.params["licensed_3"]
    r2_dot    = m2.rsquared
    r2_tilde  = m3.rsquared
    r2_max    = r2_tilde * 1.3

    beta_bound = (
        beta_hat -
        (beta_hat - beta_dot) *
        (r2_max - r2_tilde) / (r2_tilde - r2_dot)
    )
    delta = (
        (beta_hat / (beta_hat - beta_dot)) *
        ((r2_tilde - r2_dot) / (r2_max - r2_tilde))
    )

    # --- Format table ---
    def fmt(coef, se, pval):
        stars = ""
        if pval < 0.01:
            stars = "**"
        elif pval < 0.05:
            stars = "*"
        elif pval < 0.10:
            stars = "+"
        return f"{coef:.3f}{stars}", f"({se:.3f})"

    col = []

    c, s = fmt(m1.params["licensed_3"],
               m1.bse["licensed_3"],
               m1.pvalues["licensed_3"])
    col.append(c)
    col.append(s)

    c, s = fmt(m2.params["licensed_3"],
               m2.bse["licensed_3"],
               m2.pvalues["licensed_3"])
    col.append(c)
    col.append(s)

    c, s = fmt(m3.params["licensed_3"],
               m3.std_errors["licensed_3"],
               m3.pvalues["licensed_3"])
    col.append(c)
    col.append(s)

    col.append(f"({beta_bound:.3f}, {beta_hat:.3f})")
    col.append(f"{delta:.2f}")
    col.append(f"{r2_tilde:.2f}")
    col.append(f"{r2_max:.2f}")
    col.append(f"{int(m3.nobs):,}")

    index = [
        "No controls", "",
        "Demo. controls", "",
        "Full model", "",
        "β bounds",
        "δ",
        "R²",
        "Rmax",
        "Observations",
    ]

    return pd.DataFrame({"w(New Hires)": col}, index=index)

def create_robustness_licensing(df):
    """
    Robustness check comparing four alternative licensing
    definitions for five switching specifications.
    Constructs all recoded variables internally.
    Returns a formatted DataFrame showing the licensing
    coefficient and standard error for each definition.
    """
    from linearmodels.iv.absorbing import AbsorbingLS

    # --- Recode variables ---
    d = df.copy()
    d["age_num"]  = d["age"].astype(str).str.extract(r"(\d+)").astype(float)
    d["female"]   = (d["sex"].astype(str).str.contains("2. female")).astype(float)
    d["white"]    = (d["race"] == 1).astype(float)
    d["college"]  = (d["edu"] == 1).astype(float)
    d["union_d"]  = d["union"].astype(str).str.contains(
        "member|covered", case=False
    ).astype(float)

    base_controls = ["age_num", "female", "white", "college",
                     "married", "union_d", "logincome"]

    licensing_defs = {
        "licensed"  : "Occupation-based",
        "licensed_1": "Q1 only",
        "licensed_2": "Q1 + Q2",
        "licensed_3": "Q1 + Q2 + Q3 (Baseline)",
    }

    specs = [
        ("switchin_yr",    "Switch In"),
        ("switchout_yr",   "Switch Out"),
        ("switchers2_yr",  "J2N"),
        ("switchin_fn_yr", "N2J"),
        ("switchin_fj_yr", "J2J vs N2J"),
    ]

    # --- Helper ---
    def run_reg(d, depvar, lic_var, base_controls):
        controls = [lic_var] + base_controls
        sub = d.dropna(subset=[depvar] + controls).reset_index(drop=True)
        absorb_df = pd.DataFrame({
            "occ_fe"  : pd.Categorical(sub["occ2010"].astype(str)).codes,
            "state_fe": pd.Categorical(sub["statefip"].astype(str)).codes,
            "year_fe" : pd.Categorical(sub["year"].astype(str)).codes,
            "month_fe": pd.Categorical(sub["month"].astype(str)).codes,
        })
        cluster = pd.Categorical(
            sub["occ2010"].astype(str) + "_" + sub["statefip"].astype(str)
        )
        model = AbsorbingLS(
            dependent=sub[depvar].astype(float),
            exog=sub[controls].astype(float),
            absorb=absorb_df,
        )
        return model.fit(cov_type="clustered", clusters=cluster)

    # --- Run regressions ---
    rob_results = {}

    for lic_var, lic_label in licensing_defs.items():
        spec_results = {}
        for depvar, spec_label in specs:
            try:
                res = run_reg(d, depvar, lic_var, base_controls)
                spec_results[spec_label] = (res, lic_var)
            except Exception:
                spec_results[spec_label] = (None, lic_var)
        rob_results[lic_label] = spec_results

    # --- Format table ---
    def fmt(res, var):
        if res is None:
            return "—", ""
        coef = res.params.get(var, np.nan)
        se   = res.std_errors.get(var, np.nan)
        pval = res.pvalues.get(var, np.nan)
        stars = ""
        if pval < 0.01:
            stars = "**"
        elif pval < 0.05:
            stars = "*"
        elif pval < 0.10:
            stars = "+"
        return f"{coef:.3f}{stars}", f"({se:.3f})"

    spec_labels = [s[1] for s in specs]
    lic_labels  = list(licensing_defs.values())

    table_data = {}
    for spec_label in spec_labels:
        col = []
        for lic_label in lic_labels:
            res, lic_var = rob_results[lic_label][spec_label]
            coef_str, se_str = fmt(res, lic_var)
            col.append(coef_str)
            col.append(se_str)
        table_data[spec_label] = col

    index = []
    for lic_label in lic_labels:
        index.append(lic_label)
        index.append("")

    return pd.DataFrame(table_data, index=index)


# Robustness check: formats a table similar to table 4, which utilizes an alternative definition to licensing
def create_robustness_weights(df):
    """
    Robustness check comparing unweighted vs survey-weighted
    OLS regressions for five switching specifications.
    Constructs all recoded variables internally.
    Returns a formatted DataFrame showing the licensed_3
    coefficient and standard error for each specification.
    """
    from linearmodels.iv.absorbing import AbsorbingLS

    # --- Recode variables ---
    d = df.copy()
    d["age_num"]  = d["age"].astype(str).str.extract(r"(\d+)").astype(float)
    d["female"]   = (d["sex"].astype(str).str.contains("2. female")).astype(float)
    d["white"]    = (d["race"] == 1).astype(float)
    d["college"]  = (d["edu"] == 1).astype(float)
    d["union_d"]  = d["union"].astype(str).str.contains(
        "member|covered", case=False
    ).astype(float)

    controls = ["licensed_3", "age_num", "female", "white",
                "college", "married", "union_d", "logincome"]

    specs = [
        ("switchin_yr",    "Switch In"),
        ("switchout_yr",   "Switch Out"),
        ("switchers2_yr",  "J2N"),
        ("switchin_fn_yr", "N2J"),
        ("switchin_fj_yr", "J2J vs N2J"),
    ]

    # --- Helper ---
    def run_reg(d, depvar, controls, weighted=False):
        cols = [depvar] + controls
        if weighted:
            cols = cols + ["wtfinl"]
        sub = d.dropna(subset=cols).reset_index(drop=True)
        absorb_df = pd.DataFrame({
            "occ_fe"  : pd.Categorical(sub["occ2010"].astype(str)).codes,
            "state_fe": pd.Categorical(sub["statefip"].astype(str)).codes,
            "year_fe" : pd.Categorical(sub["year"].astype(str)).codes,
            "month_fe": pd.Categorical(sub["month"].astype(str)).codes,
        })
        cluster = pd.Categorical(
            sub["occ2010"].astype(str) + "_" + sub["statefip"].astype(str)
        )
        kwargs = dict(
            dependent=sub[depvar].astype(float),
            exog=sub[controls].astype(float),
            absorb=absorb_df,
        )
        if weighted:
            kwargs["weights"] = sub["wtfinl"].astype(float)
        model = AbsorbingLS(**kwargs)
        return model.fit(cov_type="clustered", clusters=cluster)

    # --- Run regressions ---
    unweighted_results = {}
    weighted_results   = {}

    for depvar, label in specs:
        unweighted_results[label] = run_reg(d, depvar, controls, weighted=False)
        weighted_results[label]   = run_reg(d, depvar, controls, weighted=True)

    # --- Format table ---
    def fmt(res, var):
        coef = res.params.get(var, np.nan)
        se   = res.std_errors.get(var, np.nan)
        pval = res.pvalues.get(var, np.nan)
        stars = ""
        if pval < 0.01:
            stars = "**"
        elif pval < 0.05:
            stars = "*"
        elif pval < 0.10:
            stars = "+"
        return f"{coef:.3f}{stars}", f"({se:.3f})"

    table_data = {}
    for label in [s[1] for s in specs]:
        col = []
        for res in [unweighted_results[label], weighted_results[label]]:
            coef_str, se_str = fmt(res, "licensed_3")
            col.append(coef_str)
            col.append(se_str)
        col.append(f"{int(unweighted_results[label].nobs):,}")
        table_data[label] = col

    index = [
        "Unweighted", "",
        "Weighted",   "",
        "Observations"
    ]

    return pd.DataFrame(table_data, index=index)

def create_extension_age_groups(df):
    """
    Extension: Heterogeneous licensing effects across
    three age groups — young (20-35), middle (36-50),
    and older (51-65) workers. Runs the five baseline
    switching specifications separately for each group
    and returns a formatted DataFrame showing the
    licensed coefficient and standard error.
    """
    from linearmodels.iv.absorbing import AbsorbingLS

    # --- Recode variables ---
    d = df.copy()
    d["age_num"]  = d["age"].astype(str).str.extract(r"(\d+)").astype(float)
    d["female"]   = (d["sex"].astype(str).str.contains("2. female")).astype(float)
    d["white"]    = (d["race"] == 1).astype(float)
    d["college"]  = (d["edu"] == 1).astype(float)
    d["union_d"]  = d["union"].astype(str).str.contains(
        "member|covered", case=False
    ).astype(float)

    controls = ["licensed", "age_num", "female", "white",
                "college", "married", "union_d", "logincome"]

    specs = [
        ("switchin_yr",    "Switch In"),
        ("switchout_yr",   "Switch Out"),
        ("switchers2_yr",  "J2N"),
        ("switchin_fn_yr", "N2J"),
        ("switchin_fj_yr", "J2J vs N2J"),
    ]

    age_groups = {
        "Young (20-35)"  : (20, 35),
        "Middle (36-50)" : (36, 50),
        "Older (51-65)"  : (51, 65),
    }

    # --- Helper ---
    def run_reg(sub, depvar, controls):
        sub = sub.dropna(subset=[depvar] + controls).reset_index(drop=True)
        if sub.shape[0] < 100:
            return None
        absorb_df = pd.DataFrame({
            "occ_fe"  : pd.Categorical(sub["occ2010"].astype(str)).codes,
            "state_fe": pd.Categorical(sub["statefip"].astype(str)).codes,
            "year_fe" : pd.Categorical(sub["year"].astype(str)).codes,
            "month_fe": pd.Categorical(sub["month"].astype(str)).codes,
        })
        cluster = pd.Categorical(
            sub["occ2010"].astype(str) + "_" + sub["statefip"].astype(str)
        )
        model = AbsorbingLS(
            dependent=sub[depvar].astype(float),
            exog=sub[controls].astype(float),
            absorb=absorb_df,
        )
        return model.fit(cov_type="clustered", clusters=cluster)

    # --- Run regressions by age group ---
    results = {}

    for grp_label, (age_min, age_max) in age_groups.items():
        grp_results = {}
        d_grp = d[
            (d["age_num"] >= age_min) &
            (d["age_num"] <= age_max)
        ].copy()

        for depvar, spec_label in specs:
            try:
                res = run_reg(d_grp, depvar, controls)
                grp_results[spec_label] = res
            except Exception:
                grp_results[spec_label] = None

        results[grp_label] = grp_results

    # --- Format table ---
    def fmt(res, var):
        if res is None:
            return "—", ""
        coef = res.params.get(var, np.nan)
        se   = res.std_errors.get(var, np.nan)
        pval = res.pvalues.get(var, np.nan)
        stars = ""
        if pval < 0.01:
            stars = "**"
        elif pval < 0.05:
            stars = "*"
        elif pval < 0.10:
            stars = "+"
        return f"{coef:.3f}{stars}", f"({se:.3f})"

    spec_labels = [s[1] for s in specs]
    grp_labels  = list(age_groups.keys())

    table_data = {}
    for grp_label in grp_labels:
        col = []
        for spec_label in spec_labels:
            res = results[grp_label][spec_label]
            coef_str, se_str = fmt(res, "licensed")
            col.append(coef_str)
            col.append(se_str)
        table_data[grp_label] = col

    index = []
    for spec_label in spec_labels:
        index.append(spec_label)
        index.append("")

    return pd.DataFrame(table_data, index=index)
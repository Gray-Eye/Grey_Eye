import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import scipy.stats as ss
import itertools
import warnings
from collections import Counter
from typing import Dict, Callable, Optional, Union, Tuple
from sklearn.preprocessing import OneHotEncoder, StandardScaler, RobustScaler, PowerTransformer

warnings.filterwarnings("ignore", category=FutureWarning)
warnings.filterwarnings("ignore", category=UserWarning)


def type_definition(df):
    num, cat = [], []
    for f in df.columns:
        (num if pd.api.types.is_numeric_dtype(df[f]) else cat).append(f)
    print(f"Numerical: {num}\nCategorical: {cat}")
    return num, cat


def get_modalities(df):
    low, rank = [], []
    for f in df.columns:
        (low if df[f].nunique() < 2 else rank).append((f, df[f].nunique()))
    rank.sort(key=lambda x: x[1])
    print(f"{len(rank)} cols with >=2 values: {rank}")
    print(f"{len(low)} useless cols: {low}")
    return tuple(low)


def drop_low_modalities(df, low_info_col):
    print(f"Before: {df.shape}")
    df = df.drop(columns=[c[0] for c in low_info_col], errors="ignore")
    print(f"After: {df.shape}")
    return df


def clean_strings(df, cat_col):
    for c in df.columns:
        if c in cat_col:
            df[c] = df[c].astype(str).apply(lambda x: ",".join(s.strip() for s in x.split(",")).lower())
            df[c] = df[c].str.replace(r"\(.*?\)", "", regex=True).str.strip()
    return df


def find_error_col(df, col, errors):
    idx = df[df[col].isin(errors)].index
    print(f"Shape: {df.shape} -> {df.shape[0] - len(idx)}")
    return df.drop(idx)


def keep_value_col(df, col, values):
    out = df[df[col].isin(values)].copy()
    print(f"Shape: {df.shape} -> {out.shape}")
    return out


def keep_unique(df, pkey, keep="first"):
    dup = df.duplicated(subset=pkey, keep=keep).sum()
    print(f"Duplicates: {dup}")
    return df[~df.duplicated(subset=pkey, keep=keep)].copy()


def get_duplicate(df, pkey, keep="first"):
    print(f"Duplicates: {df.duplicated(subset=pkey, keep=keep).sum()}")


def check_na_row(df):
    na = df.isnull().sum(axis=1).sort_values(ascending=False)
    return na.value_counts().sort_index(), df.isnull().sum().sum()


def plot_na_row(distrib_na_row=None, totalna_row=None):
    if distrib_na_row is None: return print("Error: run check_na_row first")
    plt.figure(figsize=(14, 6))
    bars = plt.bar(distrib_na_row.index, distrib_na_row.values, color="blue")
    plt.xlabel("NaN per Row"); plt.ylabel("Row Count"); plt.title("NA Distribution per Row")
    plt.xticks(distrib_na_row.index)
    for b in bars:
        plt.text(b.get_x() + b.get_width() / 2, b.get_height(), int(b.get_height()), ha="center", va="bottom")
    plt.tight_layout(); plt.show()


def fill_na_values(df, NA_filling_rules):
    for f, rule in NA_filling_rules.items():
        if f in df.columns: df[f].fillna(rule(df), inplace=True)
    return df


def conditional_fill_na(df, rules):
    df = df.copy()
    for col, rule_list in rules.items():
        for condition, fill_value in rule_list:
            m = df[col].isna() & condition(df)
            df[col] = np.where(m, fill_value, df[col])
    return df


def outlier_stat(df, num_col, cat_col):
    out = pd.DataFrame(index=df.columns)
    out.index.name = "feature"
    for f in num_col:
        q1, q3 = df[f].quantile(0.25), df[f].quantile(0.75)
        iqr = q3 - q1
        mu, sd = df[f].mean(), df[f].std()
        out.loc[f, "IQR_OUT_NB"] = df[(df[f] < max(q1 - 1.5 * iqr, 0)) | (df[f] > q3 + 1.5 * iqr)][f].count()
        out.loc[f, "Z_OUT_NB"] = df[(df[f] < mu - 3 * sd) | (df[f] > mu + 3 * sd)][f].count()
        out.loc[f, "outlier_max_iqr"] = q3 + 1.5 * iqr
        out.loc[f, "outlier_min_iqr"] = max(q1 - 1.5 * iqr, 0)
    for f in cat_col:
        m = df[f].mode()
        if not m.empty:
            out.loc[f, "mode"] = m[0]
            out.loc[f, "mode_occurrence"] = df[f].value_counts().get(m[0], 0)
    return out.reindex(index=num_col + cat_col)


def remove_z_outlier(df, num_col):
    idxs = set()
    for f in num_col:
        mu, sd = df[f].mean(), df[f].std()
        idxs |= set(df[(df[f] < mu - 3 * sd) | (df[f] > mu + 3 * sd)].index)
    print(f"Outliers: {len(idxs)}")
    return df.drop(index=idxs)


def remove_1percent_outliers(df, num_col):
    idxs = set()
    for f in num_col:
        idxs |= set(df[df[f] > df[f].quantile(0.99)].index)
    print(f"Outliers: {len(idxs)}")
    return df.drop(index=idxs)


def graphebarre(dataset):
    for f in dataset.select_dtypes(exclude=np.number).columns:
        vc = dataset[f].value_counts().nlargest(10)
        if vc.max() < 20: continue
        plt.figure(figsize=(10, 6))
        bars = plt.bar(range(len(vc)), vc.values)
        plt.xticks(range(len(vc)), [str(l)[:25] for l in vc.index], rotation=45, ha="right")
        for b in bars:
            pct = f"{100 * b.get_height() / len(dataset[f]):.1f}%"
            plt.text(b.get_x() + b.get_width() / 2, b.get_height(), f"{int(b.get_height())}\n({pct})", ha="center", va="bottom")
        plt.title(f"Top 10 Values for {f}"); plt.tight_layout(); plt.show()


def histogramme(dataset):
    for f in dataset.select_dtypes(include=np.number).columns:
        plt.figure(figsize=(12, 6))
        ax = sns.histplot(dataset[f], bins=30, kde=True, color="blue")
        total, max_h = len(dataset[f]), 0
        for p in ax.patches:
            h = p.get_height()
            if h > 0:
                ax.text(p.get_x() + p.get_width() / 2, h, f"{100 * h / total:.1f}%", ha="center", va="bottom")
            max_h = max(max_h, h)
        ax.set_ylim(0, max_h * 1.05)
        plt.title(f"Histogram of {f}"); plt.show()


def univariate_analysis(df):
    out = pd.DataFrame(index=df.columns)
    out.index.name = "feature"
    out["type"] = df.dtypes
    out["count"] = df.count()
    out["missing"] = df.isna().sum()
    out["unique"] = df.nunique()
    try: out["mode"] = df.astype(str).mode().iloc[0]
    except Exception: out["mode"] = "N/A"
    num = df.select_dtypes(include=np.number).columns
    if len(num):
        ns = df[num].agg(["min", "mean", "max", "std", "skew", "kurt", lambda x: x.quantile(0.25), lambda x: x.quantile(0.5), lambda x: x.quantile(0.75)]).T
        ns.columns = ["min", "mean", "max", "std", "skew", "kurt", "q1", "median", "q3"]
        out = out.combine_first(ns)
    histogramme(df); graphebarre(df)
    return out


def print_top_correlations(dataset, n=5, threshold=0.85):
    num = dataset.select_dtypes(include=np.number).columns.tolist()
    if not num: return [], set()
    corr = dataset[num].corr()
    high, seen = [], set()
    for f in num:
        print(f"Top {n} Correlations for {f}:")
        for o, v in corr[f].drop(f).abs().sort_values(ascending=False).head(n).items():
            print(f"  {o}: {corr[f][o]:.2f}")
            if abs(corr[f][o]) > threshold:
                p = tuple(sorted((f, o)))
                if p not in seen:
                    high.append((f, o, corr[f][o]))
                    seen.add(p)
        print("-" * 40)
    return high, seen


def count_string_occurrences(data):
    c = Counter()
    for item in data:
        for i in range(min(2, len(item))):
            c[item[i]] += 1
    return c


def corr_matrix(df):
    plt.figure(figsize=(18, 14))
    sns.heatmap(df.corr(), annot=True, cmap="coolwarm", fmt=".2f", linewidths=0.5, annot_kws={"size": 6}, cbar_kws={"shrink": 0.7})
    plt.title("Correlation Matrix"); plt.tight_layout(); plt.show()


def cramers_v(contingency_matrix):
    chi2 = ss.chi2_contingency(contingency_matrix)[0]
    n = contingency_matrix.sum().sum()
    phi2 = chi2 / n
    r, k = contingency_matrix.shape
    phi2c = max(0, phi2 - ((k - 1) * (r - 1)) / (n - 1))
    rc, kc = r - ((r - 1) ** 2) / (n - 1), k - ((k - 1) ** 2) / (n - 1)
    return np.sqrt(phi2c / min((kc - 1), (rc - 1)))


def analyse_cat_cat(df, alpha=0.05):
    cat = df.select_dtypes(exclude=np.number).columns.tolist()
    if not cat: return None
    results = []
    for i in range(len(cat)):
        for j in range(i + 1, len(cat)):
            c1, c2 = cat[i], cat[j]
            if df[c1].value_counts().iloc[0] < 15 or df[c2].value_counts().iloc[0] < 15: continue
            try:
                ct = pd.crosstab(df[c1], df[c2])
                _, p, _, _ = ss.chi2_contingency(ct)
                if p < alpha:
                    results.append({"col1": c1, "col2": c2, "p_value": p, "cramers_v": cramers_v(ct)})
            except Exception: pass
    return pd.DataFrame(results) if results else None


def bar_chart(df, feature, target_variable, roundto=4, p_threshold=0.05, sig_ttest_only=True, min_group_size=2, max_t_tests=5):
    plt.figure(figsize=(10, 6))
    if pd.api.types.is_numeric_dtype(df[feature]): cat, num = target_variable, feature
    else: cat, num = feature, target_variable
    sns.barplot(x=cat, y=num, data=df, ci=None)
    groups = df[cat].unique()
    gl, vg = [], []
    for g in groups:
        d = df[df[cat] == g][num]
        if len(d) >= min_group_size: gl.append(d); vg.append(g)
    f_stat, p_val = (ss.f_oneway(*gl) if len(gl) >= 2 else (np.nan, np.nan))
    ttests = []
    for i1, g1 in enumerate(vg):
        for i2 in range(i1 + 1, len(vg)):
            try:
                t, tp = ss.ttest_ind(df[df[cat] == g1][num], df[df[cat] == g2][num])
                ttests.append([f"{g1} - {g2}", round(t, roundto), round(tp, roundto)])
            except Exception: ttests.append([f"{g1} - {g2}", np.nan, np.nan])
    bonf = p_threshold / max(len(ttests), 1)
    ttests.sort(key=lambda x: abs(x[1]) if not np.isnan(x[1]) else 0, reverse=True)
    txt = f"ANOVA: F={round(f_stat, roundto)}, p={round(p_val, roundto)}\nBonferroni: {round(bonf, roundto)}"
    cnt = 0
    for t in ttests[:max_t_tests]:
        if not np.isnan(bonf) and t[2] <= bonf:
            txt += f"\n{t[0]}: t={t[1]}, p={t[2]}"; cnt += 1
        elif not sig_ttest_only: txt += f"\n{t[0]}: t={t[1]}, p={t[2]}"
    if sig_ttest_only and cnt == 0: txt += "\nNo significant t-tests"
    if df[feature].nunique() > 7: plt.xticks(rotation=90)
    plt.text(0.05, 0.95, txt, transform=plt.gca().transAxes, fontsize=10, verticalalignment="top",
             bbox=dict(boxstyle="round,pad=0.5", edgecolor="black", facecolor="white", alpha=0.8))
    plt.title(f"Bar Chart: {target_variable} by {feature}")
    plt.tight_layout(); plt.show()


def run_ols_with_two_features(df, target_col, feat_col):
    feat = [c for c in feat_col if c != target_col and pd.api.types.is_numeric_dtype(df[c])]
    if len(feat) < 2: return []
    import statsmodels.api as sm
    results = []
    for f1, f2 in itertools.combinations(feat, 2):
        try: results.append({"feature1": f1, "feature2": f2, "r_squared": sm.OLS(df[target_col], sm.add_constant(df[[f1, f2]])).fit().rsquared})
        except Exception: pass
    return results


def run_ols_with_three_features(df, target_col, feat_col):
    feat = [c for c in feat_col if c != target_col and pd.api.types.is_numeric_dtype(df[c])]
    if len(feat) < 3: return []
    import statsmodels.api as sm
    results = []
    for f1, f2, f3 in itertools.combinations(feat, 3):
        try: results.append({"feature1": f1, "feature2": f2, "feature3": f3, "r_squared": sm.OLS(df[target_col], sm.add_constant(df[[f1, f2, f3]])).fit().rsquared})
        except Exception: pass
    return results


def compare_r_squared_2(results):
    for i, r in enumerate(sorted(results, key=lambda x: x["r_squared"], reverse=True)):
        print(f"#{i}: ({r['feature1']}, {r['feature2']}) R²={r['r_squared']:.4f}")


def compare_r_squared_3(results):
    for i, r in enumerate(sorted(results, key=lambda x: x["r_squared"], reverse=True)):
        print(f"#{i}: ({r['feature1']}, {r['feature2']}, {r['feature3']}) R²={r['r_squared']:.4f}")


def _calculate_correlation(series, target):
    if series.isnull().all() or target.isnull().all() or series.nunique() <= 1: return np.nan
    try: return float(series.replace([np.inf, -np.inf], np.nan).corr(target, method="pearson"))
    except Exception: return np.nan


def _apply_power_transformation(series, power):
    s = series.copy()
    if power < 0:
        m = s != 0
        s.loc[~m] = np.nan
        if m.any(): s.loc[m] = s.loc[m] ** power
    elif 0 < power < 1:
        m = s > 0
        s.loc[~m] = np.nan
        if m.any(): s.loc[m] = s.loc[m] ** power
    else:
        with np.errstate(over="ignore"):
            s = s ** power
            s.replace([np.inf, -np.inf], np.nan, inplace=True)
    return s


def _apply_log_transformation(series, log_func):
    s = series.copy()
    m = s > 0
    s.loc[~m] = np.nan
    if m.any(): s.loc[m] = log_func(s.loc[m])
    return s


def _apply_scaling_transformation(series, scaler):
    if series.isnull().all() or (np.nanstd(series.astype(float)) == 0 and isinstance(scaler, (StandardScaler, PowerTransformer))):
        return pd.Series(np.nan, index=series.index)
    try:
        scaler.fit(series.values.reshape(-1, 1))
        return pd.Series(scaler.transform(series.values.reshape(-1, 1)).flatten(), index=series.index)
    except Exception: return pd.Series(np.nan, index=series.index)


TRANSFORMATIONS = {
    "power_0_25": lambda s: _apply_power_transformation(s, 0.25),
    "power_0_33": lambda s: _apply_power_transformation(s, 1 / 3),
    "power_0_50": lambda s: _apply_power_transformation(s, 0.5),
    "power_2_00": lambda s: _apply_power_transformation(s, 2),
    "power_3_00": lambda s: _apply_power_transformation(s, 5),
    "power_5_00": lambda s: _apply_power_transformation(s, 5),
    "power_8_00": lambda s: _apply_power_transformation(s, 8),
    "log2": lambda s: _apply_log_transformation(s, np.log2),
    "log10": lambda s: _apply_log_transformation(s, np.log10),
    "standard_scale": lambda s: _apply_scaling_transformation(s, StandardScaler()),
    "robust_scale": lambda s: _apply_scaling_transformation(s, RobustScaler()),
    "yeo_johnson": lambda s: _apply_scaling_transformation(s, PowerTransformer(method="yeo-johnson", standardize=True)),
}


def apply_and_test_all_transformations(current_series, target_series, transformations=None):
    if transformations is None: transformations = TRANSFORMATIONS
    return {name: _calculate_correlation(func(current_series), target_series) for name, func in transformations.items()}


def analyze_iterative_transformations(df, target, max_turns=5, min_improvement=5e-4):
    if not isinstance(df, pd.DataFrame) or target not in df.columns or not pd.api.types.is_numeric_dtype(df[target]) or df[target].isnull().all():
        print("Invalid input"); return None, None
    num = [c for c in df.select_dtypes(include=np.number).columns if c != target]
    if not num: print("No numerical features"); return None, None
    ts = df[target].dropna()
    dn = df[num].loc[ts.index]
    states, hist = {}, {}
    for c in num:
        orig = dn[c]
        ic = _calculate_correlation(orig, ts)
        if pd.isna(ic): ic = 0.0
        states[c] = {"series": orig, "best_abs": abs(ic), "best_sgn": ic, "stopped": False}
        hist[c] = [("original", ic)]
    for turn in range(1, max_turns + 1):
        improved = 0
        for c in num:
            st = states[c]
            if st["stopped"]: continue
            corrs = apply_and_test_all_transformations(st["series"], ts)
            best_t, best_s, best_a = None, np.nan, -1
            for t, v in corrs.items():
                if pd.notna(v) and abs(v) > best_a: best_a, best_s, best_t = abs(v), v, t
            if best_t and best_a > st["best_abs"] + min_improvement:
                improved += 1
                print(f"  '{c}': {st['best_sgn']:.4f} -> {best_s:.4f} via {best_t}")
                st["series"] = TRANSFORMATIONS[best_t](st["series"])
                st["best_abs"] = best_a; st["best_sgn"] = best_s
                hist[c].append((best_t, best_s))
            else: st["stopped"] = True
        if not improved: break
    sum_data = [[c, hist[c][0][1], states[c]["best_sgn"], len(hist[c]) - 1] for c in num]
    sum_df = pd.DataFrame(sum_data, columns=["Feature", "Initial Correlation", "Final Correlation", "Num Transformations"]).set_index("Feature")
    hist_cols = [f"{p}_{i}" for i in range(1, max_turns + 1) for p in ("Transform", "Corr")]
    hist_data = {c: {} for c in num}
    for c in num:
        for i in range(1, max_turns + 1):
            hist_data[c][f"Transform_{i}"] = hist[c][i][0] if i < len(hist[c]) else None
            hist_data[c][f"Corr_{i}"] = hist[c][i][1] if i < len(hist[c]) else np.nan
    hist_df = pd.DataFrame.from_dict(hist_data, orient="index").reindex(columns=hist_cols)
    return sum_df, hist_df


def create_transformed_dataframe(df, history_results):
    df_t = df.copy()
    features = history_results.index.tolist()
    for f in features:
        s = df_t[f].copy()
        for i in range(1, 6):
            tn = history_results.loc[f, f"Transform_{i}"] if f"Transform_{i}" in history_results.columns else None
            if not tn or tn == "original": continue
            if tn in TRANSFORMATIONS: s = TRANSFORMATIONS[tn](s)
            else: print(f"Warning: {tn} not found"); break
        df_t[f] = s
    return df_t


def bin_categories(df, features=None, cutoff=0.007, replace_with="other_grouped", message=True):
    if features is None: features = []
    for f in features:
        if f in df.columns and not pd.api.types.is_numeric_dtype(df[f]):
            others = df[f].value_counts()[df[f].value_counts() / df.shape[0] < cutoff].index
            df.loc[df[f].isin(others), f] = replace_with
        elif message: print(f"{f} not found")
    return df


def onehot_encode_column(df, column_name):
    enc = OneHotEncoder(handle_unknown="ignore", sparse_output=False)
    enc.fit(df[[column_name]])
    encoded = pd.DataFrame(enc.transform(df[[column_name]]), columns=enc.get_feature_names_out([column_name]), index=df.index)
    return pd.concat([df, encoded], axis=1).drop(columns=[column_name])


if __name__ == "__main__":
    import matplotlib
    matplotlib.use("Agg")
    df_test = pd.DataFrame({"a": [1, 2, 3], "b": ["x", "y", "z"]})
    num, cat = type_definition(df_test)
    assert num == ["a"]
    assert cat == ["b"]
    assert cramers_v(pd.DataFrame([[10, 5], [3, 8]])) > 0
    assert _calculate_correlation(pd.Series([1, 2, 3]), pd.Series([4, 5, 6])) == 1.0
    assert callable(univariate_analysis)
    assert callable(histogramme)
    assert callable(bin_categories)
    assert callable(onehot_encode_column)
    import io; buf = io.StringIO()
    assert get_modalities(df_test) == ()
    print("eda.py: all inline asserts passed")

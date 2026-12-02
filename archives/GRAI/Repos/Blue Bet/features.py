import io, time
from pathlib import Path
import numpy as np
import pandas as pd

BASE = Path(__file__).resolve().parent.parent
DATASETS = BASE / "data" / "processed" / "datasets"


def read_df(path):
    ext = path.suffix.lower()
    if ext == ".csv": return pd.read_csv(path)
    if ext in (".xlsx", ".xls"): return pd.read_excel(path)
    raise ValueError(f"Unsupported format: {ext}")


def write_df(df, path, index=False):
    ext = path.suffix.lower()
    path.parent.mkdir(parents=True, exist_ok=True)
    if ext == ".csv": df.to_csv(path, index=index)
    elif ext in (".xlsx", ".xls"): df.to_excel(path, index=index)
    else: raise ValueError(f"Unsupported format: {ext}")


def _get_team_match_count(team, date, df, is_home=None):
    mask = df["Date"] < date
    if is_home is True: mask &= df["Home"] == team
    elif is_home is False: mask &= df["Away"] == team
    else: mask &= (df["Home"] == team) | (df["Away"] == team)
    return mask.sum()


def _get_team_points_last_n(team, date, df, n, is_home=None):
    mask = df["Date"] < date
    if is_home is True: mask &= df["Home"] == team
    elif is_home is False: mask &= df["Away"] == team
    else: mask &= (df["Home"] == team) | (df["Away"] == team)
    matches = df[mask].tail(n)
    pts = 0
    for _, m in matches.iterrows():
        if m["Home"] == team:
            pts += 3 if m["Home_Goal"] > m["Away_Goal"] else (1 if m["Home_Goal"] == m["Away_Goal"] else 0)
        else:
            pts += 3 if m["Away_Goal"] > m["Home_Goal"] else (1 if m["Away_Goal"] == m["Home_Goal"] else 0)
    return pts


def _get_team_cleansheet(team, date, df, n, is_home=None):
    mask = df["Date"] < date
    if is_home is True: mask &= df["Home"] == team
    elif is_home is False: mask &= df["Away"] == team
    else: mask &= (df["Home"] == team) | (df["Away"] == team)
    matches = df[mask].tail(n)
    cs = 0
    for _, m in matches.iterrows():
        if m["Home"] == team and m["Away_Goal"] == 0: cs += 1
        elif m["Away"] == team and m["Home_Goal"] == 0: cs += 1
    return cs


def _get_team_goals(team, date, df, n, is_home=None, goal_type="for"):
    mask = df["Date"] < date
    if is_home is True: mask &= df["Home"] == team
    elif is_home is False: mask &= df["Away"] == team
    else: mask &= (df["Home"] == team) | (df["Away"] == team)
    matches = df[mask].tail(n)
    goals = 0
    for _, m in matches.iterrows():
        if m["Home"] == team: goals += m["Home_Goal"] if goal_type == "for" else m["Away_Goal"]
        else: goals += m["Away_Goal"] if goal_type == "for" else m["Home_Goal"]
    return goals


def world_cup_features():
    INPUT = DATASETS / "world_cup_mini_feature_engineer.xlsx"
    OUTPUT = BASE / "data" / "processed" / "context" / "world_cup_mini_fe_cleaned_4.md"
    df = read_df(INPUT)

    for c in ["Home_Odd_Mean", "Draw_Odd_Mean", "Away_Odd_Mean"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")

    df["Is_Home_Win"] = df["Home_Goal"] > df["Away_Goal"]
    df["Is_Away_Win"] = df["Away_Goal"] > df["Home_Goal"]
    df["Is_Draw"] = df["Home_Goal"] == df["Away_Goal"]
    df["Total_Goals"] = df["Home_Goal"] + df["Away_Goal"]
    df["Is_Cleansheet_Home"] = df["Away_Goal"] == 0
    df["Is_Cleansheet_Away"] = df["Home_Goal"] == 0
    gd = abs(df["Home_Goal"] - df["Away_Goal"])
    df["Is_H2_Win"] = gd >= 2
    df["Is_H3_Win"] = gd >= 3
    df["Is_Home_Favorite"] = df["Home_Odd_Mean"] < df["Away_Odd_Mean"]
    df["Is_Away_Favorite"] = df["Away_Odd_Mean"] < df["Home_Odd_Mean"]
    df["Is_Favorite_Winner"] = (df["Is_Home_Favorite"] & df["Is_Home_Win"]) | (df["Is_Away_Favorite"] & df["Is_Away_Win"])
    df["Is_Outsider_Winner"] = (df["Is_Away_Favorite"] & df["Is_Home_Win"]) | (df["Is_Home_Favorite"] & df["Is_Away_Win"])
    df["Is_HomeFavorite_Winner"] = df["Is_Home_Favorite"] & df["Is_Home_Win"]
    df["Is_AwayFavorite_Winner"] = df["Is_Away_Favorite"] & df["Is_Away_Win"]
    df["Is_HomeFavorite_H2Winner"] = df["Is_HomeFavorite_Winner"] & df["Is_H2_Win"]
    df["Is_HomeFavorite_H3Winner"] = df["Is_HomeFavorite_Winner"] & df["Is_H3_Win"]
    df = df.sort_values("Date").reset_index(drop=True)

    for w in [1, 3, 5]:
        for side, col, home in [("Hometeam", "Home", True), ("Awayteam", "Away", False)]:
            df[f"MatchCount_{side}_Home_{w}"] = df.apply(lambda r: min(_get_team_match_count(r[col], r["Date"], df, is_home=home), w), axis=1)
            df[f"MatchCount_{side}_Total_{w}"] = df.apply(lambda r: min(_get_team_match_count(r[col], r["Date"], df), w), axis=1)
            df[f"lastresultH{w}_{'Home' if home else 'Away'}"] = df.apply(lambda r: _get_team_points_last_n(r[col], r["Date"], df, w, is_home=home), axis=1)
            df[f"lastresultH{w}_Total"] = df.apply(lambda r: _get_team_points_last_n(r[col], r["Date"], df, w), axis=1)
            df[f"lastCS_H{w}_{'Home' if home else 'Away'}"] = df.apply(lambda r: _get_team_cleansheet(r[col], r["Date"], df, w, is_home=home), axis=1)
            df[f"lastCS_H{w}_Total"] = df.apply(lambda r: _get_team_cleansheet(r[col], r["Date"], df, w), axis=1)
            df[f"lastgoalsfor_H{w}_{'Home' if home else 'Away'}"] = df.apply(lambda r: _get_team_goals(r[col], r["Date"], df, w, is_home=home, goal_type="for"), axis=1)
            df[f"lastgoalsfor_H{w}_Total"] = df.apply(lambda r: _get_team_goals(r[col], r["Date"], df, w, goal_type="for"), axis=1)
            df[f"lastgoalsagainst_H{w}_{'Home' if home else 'Away'}"] = df.apply(lambda r: _get_team_goals(r[col], r["Date"], df, w, is_home=home, goal_type="against"), axis=1)
            df[f"lastgoalsagainst_H{w}_Total"] = df.apply(lambda r: _get_team_goals(r[col], r["Date"], df, w, goal_type="against"), axis=1)
            gdh = f"lastgoalsfor_H{w}_Home" if home else f"lastgoalsfor_H{w}_Away"
            gda = f"lastgoalsagainst_H{w}_Home" if home else f"lastgoalsagainst_H{w}_Away"
            gdht = f"lastgoalsfor_H{w}_Total"
            gdat = f"lastgoalsagainst_H{w}_Total"
            df[f"Goal_difference_{side}_Home_{w}"] = df[gdh] - df[gda]
            df[f"Goal_difference_{side}_Total_{w}"] = df[gdht] - df[gdat]

        df[f"Goal_difference_match_{w}_Total"] = df[f"Goal_difference_Hometeam_Total_{w}"] - df[f"Goal_difference_Awayteam_Total_{w}"]
        df[f"Goal_difference_match_{w}_Specific"] = df[f"Goal_difference_Hometeam_Home_{w}"] - df[f"Goal_difference_Awayteam_Away_{w}"]
        df[f"Goal_difference_match_{w}_Total_ratio"] = df.apply(lambda r: r[f"Goal_difference_match_{w}_Total"] / max(r[f"MatchCount_Hometeam_Total_{w}"], r[f"MatchCount_Awayteam_Total_{w}"], 1), axis=1)
        df[f"Goal_difference_match_{w}_Specific_ratio"] = df.apply(lambda r: r[f"Goal_difference_match_{w}_Specific"] / max(r[f"MatchCount_Hometeam_Home_{w}"], r[f"MatchCount_Awayteam_Away_{w}"], 1), axis=1)
        df[f"Is_Goal_difference_match_{w}_Total_ratio_fav"] = df[f"Goal_difference_match_{w}_Total_ratio"] > 0
        df[f"Is_Goal_difference_match_{w}_Specific_ratio_fav"] = df[f"Goal_difference_match_{w}_Specific_ratio"] > 0
        df[f"Is_Goal_difference_match_{w}_Total_ratio_Bigfav"] = df[f"Goal_difference_match_{w}_Total_ratio"] > 0.9
        df[f"Is_Goal_difference_match_{w}_Specific_ratio_Bigfav"] = df[f"Goal_difference_match_{w}_Specific_ratio"] > 0.9

    bool_cols = df.filter(like="Is_").columns
    df[bool_cols] = df[bool_cols].astype(int)

    OUTPUT_DATA = DATASETS / "world_cup_mini_feature_engineer_cleaned_4.xlsx"
    write_df(df, OUTPUT_DATA)

    buf = io.StringIO()
    df.info(buf=buf)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT, "w", encoding="utf-8") as f:
        f.write(f"# World Cup Cleaned DataFrame Info\n\n```text\n{buf.getvalue()}```\n")
    print(f"Saved to {OUTPUT_DATA}")


def _calculate_opportunity_score(df, odd_col, diff_col):
    m = (df[odd_col] >= 1) & (df[odd_col] <= 10) & (df[diff_col] >= -15) & (df[diff_col] <= 15)
    td = df[m][[odd_col, diff_col]].dropna()
    if len(td) < 2:
        m_slope, c = 0, 0
    else:
        m_slope, c = np.polyfit(td[odd_col], td[diff_col], 1)
    y_f = m_slope * df[odd_col] + c
    x_f = (df[diff_col] - c) / m_slope
    dx, dy = df[odd_col] - x_f, df[diff_col] - y_f
    return np.where(df[diff_col] > y_f, np.sqrt(dx ** 2 + dy ** 2), 0.0)


def player_features():
    df = read_df(DATASETS / "world_cup_player.xlsx")
    for s in ["home", "away"]:
        for r in [11, 23]:
            df[f"d_ovr_{r}_{s}"] = df[f"ovr_{r}_{s}"] - df[f"ovr_{r}_{'away' if s == 'home' else 'home'}"]
    df["Is_ovr_11_home"] = (df["d_ovr_11_home"] > 2).astype(int)
    df["Is_ovr_11_away"] = (df["d_ovr_11_away"] > 2).astype(int)
    df["Is_ovr_11_similar"] = (df["d_ovr_11_home"].abs() <= 2).astype(int)
    df["Is_ovr_11_big_home"] = (df["d_ovr_11_home"] > 5).astype(int)
    df["Is_ovr_11_big_away"] = (df["d_ovr_11_away"] > 5).astype(int)
    df["Is_ovr_11_verybig_home"] = (df["d_ovr_11_home"] > 10).astype(int)
    df["Is_ovr_11_verybig_away"] = (df["d_ovr_11_away"] > 10).astype(int)
    df["Is_ovr_23_home"] = (df["d_ovr_23_home"] > 0).astype(int)
    df["Is_ovr_23_away"] = (df["d_ovr_23_away"] > 0).astype(int)

    for label, dcol, wcol in [
        ("Is_ovr_11_home_winner", "Is_ovr_11_home", "Is_Home_Win"),
        ("Is_ovr_11_away_winner", "Is_ovr_11_away", "Is_Away_Win"),
        ("Is_ovr_11_sim_draw", "Is_ovr_11_similar", "Is_Draw"),
        ("Is_ovr_11_big_home_winner", "Is_ovr_11_big_home", "Is_Home_Win"),
        ("Is_ovr_11_big_away_winner", "Is_ovr_11_big_away", "Is_Away_Win"),
        ("Is_ovr_11_verybig_home_winner", "Is_ovr_11_verybig_home", "Is_Home_Win"),
        ("Is_ovr_11_verybig_away_winner", "Is_ovr_11_verybig_away", "Is_Away_Win"),
    ]:
        df[label] = ((df[dcol] == 1) & (df[wcol] == 1)).astype(int)

    df["OosH"] = _calculate_opportunity_score(df, "Home_Odd_Mean", "d_ovr_11_home")
    df["OosA"] = _calculate_opportunity_score(df, "Away_Odd_Mean", "d_ovr_11_away")

    OUTPUT = DATASETS / "world_cup_player_FE.xlsx"
    write_df(df, OUTPUT)
    print(f"Saved to {OUTPUT}")


def country_features():
    df = read_df(DATASETS / "df_player_mini.xlsx")
    df = df[df["country_name"].notna() & (df["country_name"] != "not found")]
    stats = []
    for country, group in df.groupby("country_name"):
        r = group["overall_rating"].dropna().sort_values(ascending=False)
        s = {"country_name": country}
        for n in [1, 3, 5, 11, 23]:
            s[f"ovr_{n}"] = r.head(n).mean()
        stats.append(s)
    result = pd.DataFrame(stats)
    for t in [70, 75, 80]:
        cnt = df[df["overall_rating"] > t].groupby("country_name").size()
        result[f"players_above_{t}"] = result["country_name"].map(cnt).fillna(0).astype(int)
    OUTPUT = DATASETS / "df_country.xlsx"
    write_df(result, OUTPUT)
    print(f"Saved to {OUTPUT}")


if __name__ == "__main__":
    assert callable(world_cup_features)
    assert callable(player_features)
    assert callable(country_features)
    df_t = pd.DataFrame({"Home": ["A"], "Away": ["B"], "Date": pd.to_datetime(["2020-01-01"])})
    assert _get_team_match_count("A", pd.to_datetime("2020-06-01"), df_t) == 1
    assert _get_team_match_count("C", pd.to_datetime("2020-06-01"), df_t) == 0
    df_cs = pd.DataFrame({"Home": ["A"], "Away": ["B"], "Home_Goal": [1], "Away_Goal": [0], "Date": pd.to_datetime(["2020-01-01"])})
    assert _get_team_cleansheet("A", pd.to_datetime("2020-06-01"), df_cs, 5) == 1
    assert _get_team_cleansheet("B", pd.to_datetime("2020-06-01"), df_cs, 5) == 0
    assert _get_team_goals("A", pd.to_datetime("2020-06-01"), df_cs, 5, goal_type="for") == 1
    assert _get_team_goals("A", pd.to_datetime("2020-06-01"), df_cs, 5, goal_type="against") == 0
    df_pts = pd.DataFrame({"Home": ["A"], "Away": ["B"], "Home_Goal": [3], "Away_Goal": [0], "Date": pd.to_datetime(["2020-01-01"])})
    assert _get_team_points_last_n("A", pd.to_datetime("2020-06-01"), df_pts, 5) == 3
    print("features.py: all inline asserts passed")

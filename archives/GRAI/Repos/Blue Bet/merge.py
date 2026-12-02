import time
from pathlib import Path
import pandas as pd
from rapidfuzz import fuzz

BASE = Path(__file__).resolve().parent.parent
RAW = BASE / "data" / "raw"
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


def _get_token_sort_match(key, choices_set, choices_list, threshold=70):
    if pd.isna(key):
        return None
    if key in choices_set:
        return key
    best, best_s = None, 0
    for c in choices_list:
        s = fuzz.token_sort_ratio(key, c)
        if s > best_s and s >= threshold:
            best_s, best = s, c
    return best


def world_cup_player():
    df_wc = read_df(DATASETS / "world_cup_mini_feature_engineer_cleaned_4.xlsx")
    df_ct = read_df(DATASETS / "df_country.xlsx")
    df = pd.merge(df_wc, df_ct, how="left", left_on="Home", right_on="country_name").drop(columns=["country_name"])
    df = pd.merge(df, df_ct, how="left", left_on="Away", right_on="country_name", suffixes=("_home", "_away")).drop(columns=["country_name"])
    unmatched = set(df[df["players_above_70_home"].isna()]["Home"].dropna().unique()) | set(df[df["players_above_70_away"].isna()]["Away"].dropna().unique())
    if unmatched:
        print(f"Unmatched countries ({len(unmatched)}):", list(unmatched)[:10])
    df = df.fillna(0)
    write_df(df, DATASETS / "world_cup_player.xlsx")
    print(f"Saved to {DATASETS / 'world_cup_player.xlsx'}")


def player_value_perf():
    start = time.time()
    df_stats = pd.read_csv(RAW / "player" / "players_data_perf_light_25_26.csv")
    df_mini = read_df(DATASETS / "df_player_mini.xlsx")
    df_mini["merge_column"] = df_mini["player_name_clean"] + " " + df_mini["club_name"]
    df_stats["merge_column"] = df_stats["Player"] + " " + df_stats["Squad"]
    keys = df_stats["merge_column"].dropna().unique()
    keys_set = set(keys)
    df_mini["_key"] = df_mini["merge_column"].apply(lambda x: _get_token_sort_match(x, keys_set, keys))
    keep = ["merge_column", "Player", "Min", "Gls", "Ast", "CrdY", "CrdR", "Sh", "SoT", "SoT%"]
    df_result = pd.merge(df_mini, df_stats[keep], how="left", left_on="_key", right_on="merge_column", suffixes=("", "_stats"))
    df_result = df_result.drop(columns=["_key", "merge_column_stats"])
    write_df(df_result, DATASETS / "df_player_stats_test.xlsx")
    print(f"Saved to {DATASETS / 'df_player_stats_test.xlsx'}")
    print(f"Pipeline done in {time.time() - start:.2f}s")


if __name__ == "__main__":
    assert callable(world_cup_player)
    assert callable(player_value_perf)
    keys = ["A B", "C D", "E F"]
    assert _get_token_sort_match("A B", set(keys), keys) == "A B"
    assert _get_token_sort_match("B A", set(keys), keys) == "A B"
    assert _get_token_sort_match(None, set(), []) is None
    assert _get_token_sort_match("X Y", set(keys), keys) is None
    print("merge.py: all inline asserts passed")

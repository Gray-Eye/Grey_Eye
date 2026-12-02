import argparse, io, re, time
from pathlib import Path
import numpy as np
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

BASE = Path(__file__).resolve().parent.parent
RAW = BASE / "data" / "raw"
PROC = BASE / "data" / "processed"
DATASETS = PROC / "datasets"

WC_SOURCE = RAW / "world_cup" / "WorldCup2026.xlsx"
PLAYER_SOURCE = RAW / "player" / "player_value_june_25.csv"
PLAYER_STATS_SOURCE = RAW / "player" / "players_data_perf_light_25_26.csv"
WC_CLEANED = DATASETS / "world_cup_mini_feature_engineer_cleaned_4.xlsx"
DF_COUNTRY = DATASETS / "df_country.xlsx"
WC_PLAYER = DATASETS / "world_cup_player.xlsx"
WC_PLAYER_FE = DATASETS / "world_cup_player_FE.xlsx"
DF_PLAYER_MINI = DATASETS / "df_player_mini.xlsx"
DF_PLAYER_STATS_TEST = DATASETS / "df_player_stats_test.xlsx"

LEAKAGE_COLS = ["Cleansheet_Home", "Cleansheet_Away", "Is_Home", "Is_Away", "Is_Draw", "Is_H2_Win", "Home_Goal", "Away_Goal"]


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


NAT_TO_COUNTRY = {
    "Albanian": "Albania", "Algerian": "Algeria", "American": "United States",
    "Andorran": "Andorra", "Angolan": "Angola", "Argentine": "Argentina",
    "Armenian": "Armenia", "Australian": "Australia", "Austrian": "Austria",
    "Azerbaijani": "Azerbaijan", "Belarusian": "Belarus", "Belgian": "Belgium",
    "Beninese": "Benin", "Bolivian": "Bolivia", "Bosnia and Herzegovina": "Bosnia & Herzegovina",
    "Brazilian": "Brazil", "British": "England", "Bulgarian": "Bulgaria",
    "Bissau-Guinean": "Guinea Bissau", "Burkinabé": "Burkina Faso",
    "Cameroonian": "Cameroon", "Canadian": "Canada", "Cape Verdean": "Cape Verde",
    "Chilean": "Chile", "Chinese": "China", "Colombian": "Colombia",
    "Costa Rican": "Costa Rica", "Croatian": "Croatia", "Cypriot": "Cyprus",
    "Czech": "Czech Republic", "Danish": "Denmark", "Dutch": "Netherlands",
    "Ecuadorian": "Ecuador", "Egyptian": "Egypt", "Emirati": "United Arab Emirates",
    "English": "England", "Estonian": "Estonia", "Finnish": "Finland",
    "French": "France", "G": "Georgia", "Gabonese": "Gabon", "Gambian": "Gambia",
    "German": "Germany", "Ghanaian": "Ghana", "Greek": "Greece",
    "Guinean": "Guinea", "Haitian": "Haiti", "Honduran": "Honduras",
    "Hungarian": "Hungary", "Icelandic": "Iceland", "Indian": "India",
    "Indonesian": "Indonesia", "Iranian": "Iran", "Iraqi": "Iraq",
    "Irish": "Ireland", "Israeli": "Israel", "Italian": "Italy",
    "Ivorian": "Ivory Coast", "Jamaican": "Jamaica", "Japanese": "Japan",
    "Jordanian": "Jordan", "Kazakhstani": "Kazakhstan", "Kenyan": "Kenya",
    "Korean": "South Korea", "Kosovan": "Kosovo", "Kuwaiti": "Kuwait",
    "Latvian": "Latvia", "Lebanese": "Lebanon", "Liberian": "Liberia",
    "Libyan": "Libya", "Lithuanian": "Lithuania", "Luxembourgian": "Luxembourg",
    "Macedonian": "North Macedonia", "Malagasy": "Madagascar", "Malawian": "Malawi",
    "Malian": "Mali", "Maltese": "Malta", "Mauritanian": "Mauritania",
    "Mexican": "Mexico", "Moldovan": "Moldova", "Montenegrin": "Montenegro",
    "Moroccan": "Morocco", "Mozambican": "Mozambique", "Nambian": "Namibia",
    "New Zealander": "New Zealand", "Nigerian": "Nigeria", "Nigerien": "Niger",
    "Northern Irish": "Northern Ireland", "Norwegian": "Norway",
    "Pakistani": "Pakistan", "Palestinian": "Palestine", "Panamanian": "Panama",
    "Paraguayan": "Paraguay", "Peruvian": "Peru", "Polish": "Poland",
    "Portuguese": "Portugal", "Puerto Rican": "Puerto Rico", "Qatari": "Qatar",
    "Romanian": "Romania", "Russian": "Russia", "Rwandan": "Rwanda",
    "Salvadoran": "Salvador", "Saudi Arabian": "Saudi Arabia",
    "Scottish": "Scotland", "Senegalese": "Senegal", "Serbian": "Serbia",
    "Sierra Leonean": "Sierra Leone", "Slovak": "Slovakia", "Slovenian": "Slovenia",
    "South African": "South Africa", "Spanish": "Spain", "Sudanese": "Sudan",
    "Surinamese": "Suriname", "Swedish": "Sweden", "Swiss": "Switzerland",
    "Syrian": "Syria", "Tajikistani": "Tajikistan", "Tanzanian": "Tanzania",
    "Togolese": "Togo", "Trinidad and Tobago": "Trinidad & Tobago",
    "Tunisian": "Tunisia", "Turkish": "Turkey", "Turkmen": "Turkmenistan",
    "Ugandan": "Uganda", "Ukranian": "Ukraine", "Uruguayan": "Uruguay",
    "Uzbekistani": "Uzbekistan", "Venezuelan": "Venezuela", "Vietnamese": "Vietnam",
    "Welsh": "Wales", "Zambian": "Zambia", "Zimbabwean": "Zimbabwe",
    "not found": "not found",
}

COUNTRY_TO_FLAG = {
    "Albania": "al", "Algeria": "dz", "Argentina": "ar", "Australia": "au",
    "Austria": "at", "Belgium": "be", "Bolivia": "bo", "Bosnia & Herzegovina": "ba",
    "Brazil": "br", "Bulgaria": "bg", "Cameroon": "cm", "Canada": "ca",
    "Chile": "cl", "China": "cn", "Colombia": "co", "Costa Rica": "cr",
    "Croatia": "hr", "Czech Republic": "cz", "Denmark": "dk", "Ecuador": "ec",
    "Egypt": "eg", "England": "gb-eng", "Estonia": "ee", "Finland": "fi",
    "France": "fr", "Gabon": "ga", "Gambia": "gm", "Georgia": "ge",
    "Germany": "de", "Ghana": "gh", "Greece": "gr", "Guinea": "gn",
    "Honduras": "hn", "Hungary": "hu", "Iceland": "is", "India": "in",
    "Indonesia": "id", "Iran": "ir", "Iraq": "iq", "Ireland": "ie",
    "Israel": "il", "Italy": "it", "Ivory Coast": "ci", "Jamaica": "jm",
    "Japan": "jp", "Jordan": "jo", "Kazakhstan": "kz", "Kenya": "ke",
    "Kosovo": "xk", "Latvia": "lv", "Lebanon": "lb", "Liberia": "lr",
    "Libya": "ly", "Lithuania": "lt", "Luxembourg": "lu", "Madagascar": "mg",
    "Malawi": "mw", "Mali": "ml", "Malta": "mt", "Mauritania": "mr",
    "Mexico": "mx", "Moldova": "md", "Montenegro": "me", "Morocco": "ma",
    "Mozambique": "mz", "Namibia": "na", "Netherlands": "nl", "New Zealand": "nz",
    "Niger": "ne", "Nigeria": "ng", "North Macedonia": "mk", "Northern Ireland": "gb-nir",
    "Norway": "no", "Pakistan": "pk", "Palestine": "ps", "Panama": "pa",
    "Paraguay": "py", "Peru": "pe", "Poland": "pl", "Portugal": "pt",
    "Qatar": "qa", "Romania": "ro", "Russia": "ru", "Saudi Arabia": "sa",
    "Scotland": "gb-sct", "Senegal": "sn", "Serbia": "rs", "Slovakia": "sk",
    "Slovenia": "si", "South Africa": "za", "South Korea": "kr", "Spain": "es",
    "Sudan": "sd", "Suriname": "sr", "Sweden": "se", "Switzerland": "ch",
    "Syria": "sy", "Tajikistan": "tj", "Tanzania": "tz", "Togo": "tg",
    "Tunisia": "tn", "Turkey": "tr", "Uganda": "ug", "Ukraine": "ua",
    "United Arab Emirates": "ae", "United States": "us", "Uruguay": "uy",
    "Uzbekistan": "uz", "Venezuela": "ve", "Vietnam": "vn", "Wales": "gb-wls",
    "Zambia": "zm", "Zimbabwe": "zw",
}


def clean_player():
    df = pd.read_csv(PLAYER_SOURCE)
    df["player_name_clean"] = df["description"].str.extract(r"^([^(\(]+)", expand=False).str.strip()
    p1 = r"(?:\) is a|\) is an)\s+([A-Za-zÀ-ÿ\s'-]+?)\s+(?:association\s+|professional\s+)?(?:footballer|soccer)"
    p2 = r"is a footballer from\s+([A-Za-zÀ-ÿ\s'-]+?)\s*\(?"
    df["nationality"] = df["description"].str.extract(p1, expand=False)
    mask = df["nationality"].isna()
    df.loc[mask, "nationality"] = df.loc[mask, "description"].str.extract(p2, expand=False)
    df["nationality"] = df["nationality"].str.strip().fillna("not found")
    df["country_name"] = df["nationality"].map(NAT_TO_COUNTRY)
    df["country_code"] = df["country_name"].map(lambda x: COUNTRY_TO_FLAG.get(x, x))
    df["dob"] = pd.to_datetime(df["dob"], errors="coerce")
    ref = pd.to_datetime("2025-06-30")
    df["age"] = ((ref - df["dob"]).dt.days / 365.25).apply(lambda x: int(x) if pd.notnull(x) else None)
    df["grow"] = df["potential"] - df["overall_rating"]
    cols = [c for c in ["player_name_clean", "overall_rating", "positions", "age", "potential",
                         "club_name", "country_name", "player_id", "dob", "value", "wage",
                         "specialities", "nationality", "grow", "country_code"] if c in df.columns]
    df_mini = df[cols].drop_duplicates(subset="player_name_clean", keep="first")
    write_df(df_mini, DF_PLAYER_MINI)
    print(f"Saved to {DF_PLAYER_MINI}")


def analysis():
    df = read_df(WC_PLAYER_FE)
    sns.set_theme(style="whitegrid")
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    for idx, (col, color, xlim, ylim, title) in enumerate([
        ("Home_Odd_Mean", "blue", None, None, "Full"),
        ("Away_Odd_Mean", "orange", None, None, "Full"),
        ("Home_Odd_Mean", "blue", (1, 10), (-10, 15), "Zoomed"),
        ("Away_Odd_Mean", "orange", (1, 3), None, "Zoomed"),
    ]):
        ax = axes[idx // 2][idx % 2]
        dcol = "d_ovr_11_home" if "Home" in title else "d_ovr_11_away"
        sns.scatterplot(data=df, x=col, y=dcol, alpha=0.7, ax=ax, color=color)
        if xlim: ax.set_xlim(*xlim)
        if ylim: ax.set_ylim(*ylim)
        ax.set_title(f"{col} vs. {dcol} ({title})")
    plt.tight_layout()
    plt.show()


def main():
    parser = argparse.ArgumentParser(description="Blue Bet pipeline")
    sub = parser.add_subparsers(dest="command")
    sub.add_parser("clean-player")
    sub.add_parser("analysis")
    args = parser.parse_args()
    if args.command == "clean-player": clean_player()
    elif args.command == "analysis": analysis()
    else: parser.print_help()


if __name__ == "__main__":
    main()

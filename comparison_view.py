from html import escape
from pathlib import Path

import pandas as pd
import streamlit as st


DATA_DIR = Path(__file__).resolve().parent / "data"
TOURS = ["WTA", "ATP", "CHALLENGER"]
MATCHUP_METRICS = {
    "Ace%": {"column": "Ace%", "higher_is_better": True},
    "DF%": {"column": "DF%", "higher_is_better": False},
    "First Serve In%": {"column": "1stIn", "higher_is_better": True},
}
PERFORMANCE_METRICS = {
    "Ace%": ("serving", "Ace%"),
    "Aces per Match": ("serving", "Aces per Match"),
    "Ace Against%": ("returning", "vAce%"),
    "DF%": ("serving", "DF%"),
    "DFs per Match": ("serving", "DFs per Match"),
    "DF Against%": ("returning", "vDF%"),
    "First Serve In%": ("serving", "1stIn"),
}
# Lower values are treated as favorable for these metrics.
# Opponent based statistics do not directly measure returning ability.
LOWER_IS_FAVORABLE = {"DF%", "DFs per Match", "Ace Against%"}


# CSS is namespaced to avoid affecting the annual dashboards in app.py.
STYLES = """
<style>
.tmv3 {
    font-family: Inter,-apple-system,BlinkMacSystemFont,"Segoe UI",Arial,sans-serif;
    color: #142c4b;
    font-size: 14px;
    line-height: 1.5;
}
.tmv3 * {
    box-sizing: border-box;
}
.tmv3 .hero {
    position: relative;
    overflow: hidden;
    background: linear-gradient(115deg,#0e2848 15%,#24527e 100%);
    border-radius: 15px;
    padding: 30px 35px;
    color: #fff;
    margin: 8px 0 9px;
    box-shadow: 0 7px 25px #15365912;
}
.tmv3 .hero:after {
    content: "";
    position: absolute;
    border: 2px solid #afcce71e;
    border-radius: 50%;
    width: 350px;
    height: 350px;
    right: -95px;
    bottom: -240px;
    box-shadow: 0 0 0 40px #ffffff09,0 0 0 85px #ffffff06;
    pointer-events: none;
}
.tmv3 .hero-inner {
    position: relative;
    z-index: 1;
}
.tmv3 .hero-top {
    display: flex;
    gap: 12px;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
}
.tmv3 .hero-eyebrow {
    font-size: 12px;
    letter-spacing: 1.6px;
    font-weight: 750;
    color: #c0d9f1;
}
.tmv3 .season-tag {
    font-size: 13px;
    font-weight: 700;
    letter-spacing: .2px;
    background: #ffffff16;
    border: 1px solid #ffffff40;
    border-radius: 24px;
    padding: 7px 15px;
    color: white;
}
.tmv3 .hero h1 {
    margin: 15px 0 9px!important;
    font-family: Arial,sans-serif;
    font-size: 35px!important;
    line-height: 1.16!important;
    letter-spacing: -.5px;
    font-weight: 750!important;
    color: white!important;
}
.tmv3 .hero p {
    margin: 0;
    color: #e1ebf5;
    font-size: 15px;
    max-width: 820px;
    line-height: 1.6;
}
.tmv3 .matchup-heading {
    margin: 27px 0 25px;
}
.tmv3 .eyebrow {
    color: #557b9f;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 1.3px;
}
.tmv3 .matchup-heading h2 {
    font-family: Arial,sans-serif;
    color: #183657!important;
    margin: 5px 0 5px!important;
    font-size: 27px!important;
    line-height: 1.22!important;
    overflow-wrap: anywhere;
}
.tmv3 .matchup-heading p {
    font-size: 13px;
    color: #667b92;
    margin: 0;
}
.tmv3 .section {
    margin-top: 32px;
}
.tmv3 .section-title {
    background: linear-gradient(90deg,#e4ecf8,#f0f5fb);
    border-left: 5px solid #244e78;
    border-radius: 10px;
    padding: 17px 21px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
    flex-wrap: wrap;
}
.tmv3 .section-title h2 {
    font-family: Arial,sans-serif;
    font-size: 24px!important;
    line-height: 1.23;
    margin: 2px 0 0!important;
    color: #163354!important;
}
.tmv3 .section-title p {
    color: #526e87;
    font-size: 12px;
    margin: 0;
    max-width: 385px;
}
.tmv3 .section-num {
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 1.4px;
    color: #658db4;
}
.tmv3 .player-grid {
    display: grid;
    grid-template-columns: repeat(2,minmax(0,1fr));
    gap: 18px;
    margin-top: 19px;
}
.tmv3 .player-card,.tmv3 .summary-card,.tmv3 .analysis-card,.tmv3 .surface-card {
    background: #fff;
    border: 1px solid #d7e2ee;
    border-radius: 12px;
    overflow: hidden;
    min-width: 0;
    box-shadow: 0 3px 15px #092f4c09;
}
.tmv3 .player-head,.tmv3 .summary-head,.tmv3 .analysis-head,.tmv3 .surface-head {
    background: linear-gradient(110deg,#102b4b,#285780);
    color: white;
}
.tmv3 .player-head {
    padding: 15px 19px;
    display: flex;
    gap: 12px;
    align-items: center;
}
.tmv3 .player-head .count {
    border: 1px solid #aac4db65;
    border-radius: 8px;
    padding: 7px 10px;
    color: #ccdeed;
    font-size: 12px;
    font-weight: 800;
}
.tmv3 .player-head h3 {
    font-family: Arial,sans-serif;
    margin: 0!important;
    font-size: 17px!important;
    line-height: 1.24!important;
    color: white!important;
    overflow-wrap: anywhere;
}
.tmv3 .player-head small {
    color: #b8d0e6;
    font-size: 10px;
    letter-spacing: 1.2px;
    font-weight: 750;
}
.tmv3 .table-scroll {
    width: 100%;
    overflow-x: auto;
}
.tmv3 table {
    border-spacing: 0;
    border-collapse: collapse;
    width: 100%;
    text-align: left;
    font-size: 12px;
}
.tmv3 th {
    background: #eff4fa;
    color: #536f8a;
    font-weight: 750;
    white-space: nowrap;
    padding: 12px 11px;
    border-bottom: 1px solid #d7e2ee;
    text-align: left;
}
.tmv3 td {
    padding: 12px 11px;
    border-bottom: 1px solid #e9eef5;
    vertical-align: middle;
    color: #263f59;
}
.tmv3 tr:last-child td {
    border-bottom: 0;
}
.tmv3 td.metric-name {
    font-weight: 750;
    color: #193657;
}
.tmv3 .num {
    text-align: right;
    white-space: nowrap;
    font-variant-numeric: tabular-nums;
}
.tmv3 th.num {
    text-align: right;
}
.tmv3 .direction-pill {
    display: inline-block;
    border-radius: 20px;
    padding: 4px 8px;
    font-size: 10px;
    font-weight: 750;
    white-space: nowrap;
}
.tmv3 .direction-pill.up {
    color: #14664f;
    background: #e7f4ec;
}
.tmv3 .direction-pill.down {
    color: #a24142;
    background: #fceced;
}
.tmv3 .direction-pill.flat {
    color: #5d7189;
    background: #ecf1f6;
}
.tmv3 .footnote {
    margin: 11px 2px 0;
    font-size: 11px;
    color: #61758b;
    line-height: 1.5;
}
.tmv3 .summary-grid {
    display: grid;
    grid-template-columns: repeat(3,minmax(0,1fr));
    gap: 17px;
    margin-top: 19px;
}
.tmv3 .summary-head {
    padding: 13px 16px;
    display: flex;
    gap: 9px;
    align-items: center;
}
.tmv3 .symbol {
    display: grid;
    place-items: center;
    width: 30px;
    height: 30px;
    flex: none;
    border-radius: 7px;
    border: 1px solid #bfd6e366;
    color: #d7e7f5;
    font-weight: 850;
    font-size: 11px;
}
.tmv3 .summary-head h3 {
    font-size: 17px!important;
    color: white!important;
    margin: 0!important;
}
.tmv3 .summary-leaders {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 0;
    padding: 17px 9px 14px;
    min-height: 124px;
}
.tmv3 .leader {
    padding: 0 10px;
    min-width: 0;
}
.tmv3 .leader+.leader {
    border-left: 1px solid #dce6f0;
}
.tmv3 .mini-label {
    font-size: 10px;
    font-weight: 850;
    letter-spacing: .8px;
    color: #587da0;
    display: block;
    margin-bottom: 8px;
}
.tmv3 .leader strong {
    font-size: 13px;
    line-height: 1.32;
    display: block;
    overflow-wrap: anywhere;
}
.tmv3 .leader b {
    display: block;
    margin-top: 8px;
    font-size: 21px;
    color: #1d4c79;
    font-variant-numeric: tabular-nums;
}
.tmv3 .summary-outcome {
    margin: 0 13px 14px;
    border-radius: 9px;
    background: #e8f1fb;
    color: #1d4d7b;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 7px;
    padding: 11px 12px;
    font-size: 12px;
    font-weight: 750;
}
.tmv3 .summary-outcome b {
    font-variant-numeric: tabular-nums;
    text-align: right;
}
.tmv3 .analysis-card {
    margin-top: 19px;
}
.tmv3 .analysis-head {
    display: flex;
    align-items: center;
    gap: 13px;
    padding: 14px 19px;
}
.tmv3 .analysis-head .index {
    font-weight: 800;
    font-size: 12px;
    color: #b8d6e9;
    padding-right: 12px;
    border-right: 1px solid #b9cce270;
}
.tmv3 .analysis-head h3 {
    color: #fff!important;
    font-family: Arial,sans-serif;
    margin: 0!important;
    font-size: 19px!important;
}
.tmv3 .analysis-head .period {
    margin-left: auto;
    color: #cadfed;
    font-size: 12px;
}
.tmv3 .analysis-body {
    padding: 19px 21px 20px;
}
.tmv3 .analysis-grid {
    display: grid;
    grid-template-columns: 1.06fr .94fr;
    gap: 20px;
    align-items: stretch;
}
.tmv3 .detail-table {
    border: 1px solid #d9e4ef;
    border-radius: 9px;
    overflow: hidden;
}
.tmv3 .detail-table td,.tmv3 .detail-table th {
    padding: 11px 10px;
}
.tmv3 .adv-row {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 11px;
    margin-top: 11px;
}
.tmv3 .adv-box {
    background: #e9f2fb;
    border-radius: 9px;
    padding: 13px 14px;
    min-width: 0;
}
.tmv3 .adv-box strong {
    font-size: 13px;
    line-height: 1.3;
    display: block;
    overflow-wrap: anywhere;
}
.tmv3 .adv-box b {
    display: block;
    margin-top: 5px;
    font-size: 22px;
    line-height: 1.25;
    color: #1c4a78;
    font-variant-numeric: tabular-nums;
}
.tmv3 .chart-box {
    border: 1px solid #d9e4ef;
    border-radius: 9px;
    padding: 13px 15px;
    min-width: 0;
}
.tmv3 .chart-top {
    display: flex;
    justify-content: space-between;
    gap: 10px;
    flex-wrap: wrap;
    align-items: center;
}
.tmv3 .chart-top strong {
    font-size: 12px;
    color: #173759;
}
.tmv3 .legend {
    display: flex;
    gap: 12px;
    font-size: 10px;
    color: #577490;
    font-weight: 700;
}
.tmv3 .legend i {
    display: inline-block;
    width: 9px;
    height: 9px;
    border-radius: 2px;
    margin-right: 4px;
    vertical-align: middle;
}
.tmv3 .legend i.old {
    background: #90bee2;
}
.tmv3 .legend i.new {
    background: #205584;
}
.tmv3 .bar-plot {
    display: flex;
    align-items: flex-end;
    justify-content: space-around;
    gap: 10px;
    height: 170px;
    margin: 18px 3px 37px;
    border-bottom: 1px solid #adbfce;
}
.tmv3 .bar-group {
    display: flex;
    flex-direction: column;
    align-items: stretch;
    justify-content: flex-end;
    height: 100%;
    width: 43%;
    max-width: 160px;
    position: relative;
}
.tmv3 .bars {
    display: flex;
    gap: 7px;
    align-items: flex-end;
    justify-content: center;
    height: 100%;
}
.tmv3 .bar {
    position: relative;
    width: 37%;
    max-width: 52px;
    border-radius: 4px 4px 0 0;
    min-height: 0;
}
.tmv3 .bar.old {
    background: #90bee2;
}
.tmv3 .bar.new {
    background: #205584;
}
.tmv3 .bar span {
    position: absolute;
    top: -18px;
    left: 50%;
    transform: translateX(-50%);
    font-size: 10px;
    color: #334e65;
    white-space: nowrap;
    font-weight: 750;
}
.tmv3 .bar-name {
    position: absolute;
    top: calc(100% + 7px);
    left: -15%;
    width: 130%;
    font-size: 10px;
    line-height: 1.2;
    text-align: center;
    color: #5e7690;
    overflow-wrap: anywhere;
}
.tmv3 .chart-note {
    font-size: 10px;
    color: #75889c;
    margin-top: 2px;
}
.tmv3 .chart-empty {
    height: 178px;
    display: grid;
    place-items: center;
    color: #607992;
    font-size: 13px;
}
.tmv3 .shift {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 14px;
    background: #e1edf9;
    border-radius: 9px;
    margin-top: 16px;
    padding: 14px 18px;
}
.tmv3 .shift span {
    font-size: 11px;
    letter-spacing: .9px;
    font-weight: 850;
    color: #5078a0;
}
.tmv3 .shift strong {
    font-size: 17px;
    color: #193f6c;
    text-align: right;
    overflow-wrap: anywhere;
}
.tmv3 .takeaway {
    margin-top: 10px;
    padding: 12px 15px;
    border-left: 3px solid #4b7ead;
    border-radius: 7px;
    background: #f1f7fe;
    display: flex;
    gap: 14px;
    align-items: center;
    color: #385e82;
}
.tmv3 .takeaway b {
    font-size: 10px;
    letter-spacing: 1px;
    flex: none;
}
.tmv3 .takeaway p {
    font-size: 12px;
    margin: 0;
}
.tmv3 .surface-grid {
    display: grid;
    grid-template-columns: repeat(3,minmax(0,1fr));
    gap: 16px;
    margin-top: 12px;
}
.tmv3 .surface-head {
    padding: 14px 15px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
}
.tmv3 .surface-head h3 {
    margin: 0!important;
    font-size: 17px!important;
    color: #fff!important;
}
.tmv3 .surface-head span {
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 1px;
    color: #c8dced;
}
.tmv3 .surface-card table {
    font-size: 11px;
}
.tmv3 .surface-card td,.tmv3 .surface-card th {
    padding: 10px 8px;
    white-space: normal;
    overflow-wrap: anywhere;
}
.tmv3 .surface-card td.num,.tmv3 .surface-card th.num {
    white-space: nowrap;
}
.tmv3 .surface-advantages {
    display: grid;
    grid-template-columns: 1fr 1fr;
    margin: 12px 10px 0;
    border-radius: 9px;
    background: #f0f5fb;
}
.tmv3 .surface-advantages>div {
    padding: 11px 10px;
    min-width: 0;
}
.tmv3 .surface-advantages>div+div {
    border-left: 1px solid #d7e2ee;
}
.tmv3 .surface-advantages strong {
    font-size: 12px;
    line-height: 1.32;
    display: block;
    overflow-wrap: anywhere;
}
.tmv3 .surface-advantages b {
    color: #24547c;
    font-size: 14px;
    display: block;
    margin-top: 4px;
}
.tmv3 .surface-shift {
    background: #e5effb;
    border-radius: 8px;
    margin: 10px 10px 0;
    padding: 12px;
}
.tmv3 .surface-shift strong {
    color: #1a4a77;
    font-size: 13px;
    line-height: 1.35;
    display: block;
    overflow-wrap: anywhere;
}
.tmv3 .surface-insight {
    margin: 10px 12px 14px;
    color: #607b94;
    font-size: 11px;
    line-height: 1.5;
}
@media(max-width:1100px) {
    .tmv3 .summary-grid {
        grid-template-columns: 1fr 1fr;
    }
    .tmv3 .surface-grid {
        grid-template-columns: 1fr 1fr;
    }
    .tmv3 .analysis-grid {
        grid-template-columns: 1fr;
    }
    .tmv3 .chart-box {
        min-height: 250px;
    }
}
@media(max-width:730px) {
    .tmv3 .hero {
        padding: 25px 22px;
    }
    .tmv3 .hero h1 {
        font-size: 29px!important;
    }
    .tmv3 .player-grid,.tmv3 .summary-grid,.tmv3 .surface-grid {
        grid-template-columns: 1fr;
    }
    .tmv3 .section-title h2 {
        font-size: 22px!important;
    }
    .tmv3 .matchup-heading h2 {
        font-size: 23px!important;
    }
    .tmv3 .analysis-body {
        padding: 14px;
    }
    .tmv3 .analysis-head .period {
        display: none;
    }
    .tmv3 .shift {
        align-items: flex-start;
        flex-direction: column;
        gap: 5px;
    }
    .tmv3 .shift strong {
        text-align: left;
    }
    .tmv3 .adv-row {
        gap: 8px;
    }
    .tmv3 .adv-box {
        padding: 11px;
    }
    .tmv3 .adv-box b {
        font-size: 18px;
    }
    .tmv3 .table-scroll {
        overflow-x: auto;
    }
}
</style>
"""


def _h(value):
    """Escape data used inside the HTML presentation."""
    return escape(str(value), quote=True)


def _number(value):
    """Convert percentages and numeric values into numbers."""
    return pd.to_numeric(str(value).replace("%", ""), errors="coerce")


def _fmt(value, *, percent=False, signed=False, suffix=""):
    if pd.isna(value):
        return "—"
    number = float(value)
    text = f"{number:+.2f}" if signed else f"{number:.2f}"
    return f"{text}{'%' if percent else ''}{suffix}"


def _short_player(player):
    return player.rsplit(" (", 1)[0]


@st.cache_data
def load_comparison_players(start_season, end_season):
    players = set()
    for season in (start_season, end_season):
        for tour in TOURS:
            file_path = DATA_DIR / f"{tour.lower()}_{season}_serving_overall.csv"
            if not file_path.exists():
                continue
            df = pd.read_csv(file_path)
            for player in df["Player"].dropna().unique():
                players.add(f"{str(player).strip()} ({tour})")
    return sorted(players)


@st.cache_data
def load_comparison_stats(player_label, season, surface="Overall"):
    player_name, tour = player_label.rsplit(" (", 1)
    tour = tour.rstrip(")")
    results = {}
    for stat_type in ("serving", "returning"):
        file_path = (
            DATA_DIR
            / f"{tour.lower()}_{season}_{stat_type}_{surface.lower()}.csv"
        )
        if not file_path.exists():
            results[stat_type] = None
            continue
        df = pd.read_csv(file_path)
        player_row = df.loc[df["Player"] == player_name]
        results[stat_type] = (
            player_row.iloc[0].to_dict() if not player_row.empty else None
        )
    return results


def get_matchup_metric_value(player, season, metric, surface="Overall"):
    stats = load_comparison_stats(player, season, surface)
    serving = stats["serving"] or {}
    column = MATCHUP_METRICS[metric]["column"]
    return _number(serving.get(column))


def prepare_matchup_data(
    player_a, player_b, start_season, end_season, metric, surface="Overall"
):
    values_by_season = {}
    advantage_by_season = {}
    for season in (start_season, end_season):
        value_a = get_matchup_metric_value(player_a, season, metric, surface)
        value_b = get_matchup_metric_value(player_b, season, metric, surface)
        values_by_season[season] = {player_a: value_a, player_b: value_b}
        advantage_by_season[season] = value_a - value_b
    return values_by_season, advantage_by_season


def _adjusted_gaps(raw_gaps, start_season, end_season, metric):
    sign = 1 if MATCHUP_METRICS[metric]["higher_is_better"] else -1
    return {season: raw_gaps[season] * sign for season in (start_season, end_season)}


def _advantage_text(gap, player_a, player_b):
    if pd.isna(gap):
        return "—", "—"
    if abs(gap) < 1e-9:
        return "Equal", "0.00 pp"
    return (player_a if gap > 0 else player_b), _fmt(abs(gap), suffix=" pp")


def _gap_outcome(old_gap, new_gap, player_a, player_b, metric):
    """Summarize changes in statistical advantage between seasons."""
    if pd.isna(old_gap) or pd.isna(new_gap):
        return ("Insufficient data", "—", "Insufficient data to assess the change.")
    delta = new_gap - old_gap
    shift = (
        "No shift" if abs(delta) < 1e-9
        else f"{abs(delta):.2f} pp toward {player_a if delta > 0 else player_b}"
    )
    if old_gap * new_gap < -1e-9:
        old_leader = player_a if old_gap > 0 else player_b
        new_leader = player_a if new_gap > 0 else player_b
        return ("Advantage switched", shift,
                f"The {metric} advantage switched from {old_leader} to {new_leader}.")
    if abs(new_gap) < 1e-9 and abs(old_gap) >= 1e-9:
        return ("Gap closed", shift, f"The {metric} gap closed completely.")
    if abs(old_gap) < 1e-9 and abs(new_gap) >= 1e-9:
        leader = player_a if new_gap > 0 else player_b
        return ("Advantage established", shift,
                f"{leader} established a {metric} advantage.")
    if abs(new_gap) > abs(old_gap) + 1e-9:
        return ("Gap widened", shift,
                f"The {metric} gap widened by {abs(new_gap) - abs(old_gap):.2f} pp.")
    if abs(new_gap) < abs(old_gap) - 1e-9:
        return ("Gap narrowed", shift,
                f"The {metric} gap narrowed by {abs(old_gap) - abs(new_gap):.2f} pp.")
    return ("No change", shift, f"The {metric} gap remained unchanged.")


def _section_heading(index, label, title, subtitle):
    return f"""
    <section class="section"><div class="section-title">
      <div><div class="section-num">{_h(index)} / {_h(label)}</div>
      <h2>{_h(title)}</h2></div><p>{_h(subtitle)}</p>
    </div></section>
    """


def _table(columns, rows, numeric_cols=()):
    heads = "".join(
        f'<th class="{"num" if i in numeric_cols else ""}">{_h(name)}</th>'
        for i, name in enumerate(columns)
    )
    body = []
    for row in rows:
        cells = "".join(
            f'<td class="{"num" if i in numeric_cols else "metric-name" if i == 0 else ""}">{cell}</td>'
            for i, cell in enumerate(row)
        )
        body.append(f"<tr>{cells}</tr>")
    return '<div class="table-scroll"><table><thead><tr>' + heads + '</tr></thead><tbody>' + "".join(body) + '</tbody></table></div>'


def _performance_cards(player_a, player_b, start_season, end_season):
    result = []
    for idx, player in enumerate((player_a, player_b), start=1):
        seasons = {s: load_comparison_stats(player, s) for s in (start_season, end_season)}
        rows = []
        for metric, (stat_type, col) in PERFORMANCE_METRICS.items():
            old = _number((seasons[start_season][stat_type] or {}).get(col))
            new = _number((seasons[end_season][stat_type] or {}).get(col))
            change = new - old
            percent = "%" in metric
            if pd.isna(change):
                direction, cls = "—", "flat"
            elif abs(change) < 1e-9:
                direction, cls = "No change", "flat"
            else:
                favorable = change < 0 if metric in LOWER_IS_FAVORABLE else change > 0
                direction, cls = ("Favorable", "up") if favorable else ("Unfavorable", "down")
            rows.append([
                _h(metric),
                _h(_fmt(old, percent=percent)),
                _h(_fmt(new, percent=percent)),
                _h(_fmt(change, signed=True, suffix=" pp" if percent else "")),
                f'<span class="direction-pill {cls}">{_h(direction)}</span>',
            ])
        result.append(f"""
        <article class="player-card"><div class="player-head">
          <span class="count">0{idx}</span><div><small>PLAYER {idx} / SEASON EVOLUTION</small>
          <h3>{_h(player)}</h3></div>
        </div>{_table(["Metric", str(start_season), str(end_season), "Change", "Direction"], rows, (1,2,3))}</article>
        """)
    return '<div class="tmv3"><div class="player-grid">' + "".join(result) + '</div><p class="footnote">Direction labels use metric specific conventions; opponent based rates describe opponent behaviour and do not establish returning ability. Changes in percentage metrics are percentage points (pp).</p></div>'


def _summary_card(metric, old_gap, new_gap, start_season, end_season, player_a, player_b):
    leader_old, amount_old = _advantage_text(old_gap, player_a, player_b)
    leader_new, amount_new = _advantage_text(new_gap, player_a, player_b)
    outcome, shift, _ = _gap_outcome(old_gap, new_gap, player_a, player_b, metric)
    delta_label = (
        "—" if pd.isna(old_gap) or pd.isna(new_gap)
        else f"{abs(new_gap - old_gap):.2f} pp shift"
    )
    symbol = {"Ace%": "A", "DF%": "D", "First Serve In%": "1st"}[metric]
    return f"""
    <article class="summary-card">
      <div class="summary-head"><span class="symbol">{symbol}</span><h3>{_h(metric)}</h3></div>
      <div class="summary-leaders">
        <div class="leader"><span class="mini-label">{start_season} ADVANTAGE</span>
          <strong>{_h(leader_old)}</strong><b>{_h(amount_old)}</b></div>
        <div class="leader"><span class="mini-label">{end_season} ADVANTAGE</span>
          <strong>{_h(leader_new)}</strong><b>{_h(amount_new)}</b></div>
      </div>
      <div class="summary-outcome"><span>{_h(outcome)}</span>
        <b>{_h(delta_label)}</b></div>
    </article>
    """


def _detail_table(values, player_a, player_b, start_season, end_season):
    rows = []
    for player in (player_a, player_b):
        old, new = values[start_season][player], values[end_season][player]
        rows.append([
            _h(player), _h(_fmt(old, percent=True)), _h(_fmt(new, percent=True)),
            _h(_fmt(new - old, signed=True, suffix=" pp")),
        ])
    return _table(["Player", str(start_season), str(end_season), "Change (pp)"], rows, (1,2,3))


def _advantage_box(season, gap, player_a, player_b):
    leader, amount = _advantage_text(gap, player_a, player_b)
    return f"""
    <div class="adv-box"><span class="mini-label">{season} ADVANTAGE</span>
      <strong>{_h(leader)}</strong><b>{_h(amount)}</b></div>
    """


def _chart(values, metric, start_season, end_season, player_a, player_b):
    player_list = (player_a, player_b)
    val_list = [values[s][p] for p in player_list for s in (start_season, end_season)]
    valid = [max(float(v), 0) for v in val_list if pd.notna(v)]
    if not valid:
        inner = '<div class="chart-empty">No values available for this comparison.</div>'
    else:
        maximum = max(max(valid) * 1.13, 1.0)
        groups = []
        for player in player_list:
            bars = []
            for season, cls in ((start_season, "old"), (end_season, "new")):
                v = values[season][player]
                if pd.isna(v):
                    bars.append('<div class="bar" style="height:0"></div>')
                else:
                    height = min(100.0, max(0.0, float(v) / maximum * 100))
                    bars.append(
                        f'<div class="bar {cls}" style="height:{height:.3f}%">'
                        f'<span>{_h(_fmt(v, percent=True))}</span></div>'
                    )
            groups.append(f'<div class="bar-group"><div class="bars">{"".join(bars)}</div><div class="bar-name">{_h(_short_player(player))}</div></div>')
        inner = '<div class="bar-plot">' + "".join(groups) + '</div>'
    return f"""
    <div class="chart-box">
      <div class="chart-top"><strong>{_h(metric)} by Player &amp; Season</strong>
        <span class="legend"><span><i class="old"></i>{start_season}</span>
        <span><i class="new"></i>{end_season}</span></span></div>
      {inner}<div class="chart-note">Bars use a zero baseline and are scaled within this metric.</div>
    </div>
    """


def _analysis_panel(metric, index, values, gaps, player_a, player_b, start_season, end_season):
    old_gap, new_gap = gaps[start_season], gaps[end_season]
    outcome, shift, takeaway = _gap_outcome(old_gap, new_gap, player_a, player_b, metric)
    if metric == "DF%":
        takeaway += " Lower double fault percentages are generally more favorable."
    return f"""
    <article class="analysis-card"><div class="analysis-head">
      <span class="index">0{index}</span><h3>{_h(metric)} Evolution</h3>
      <span class="period">{start_season} vs. {end_season}</span></div>
      <div class="analysis-body">
        <div class="analysis-grid">
          <div><div class="detail-table">{_detail_table(values, player_a, player_b, start_season, end_season)}</div>
            <div class="adv-row">
              {_advantage_box(start_season, old_gap, player_a, player_b)}
              {_advantage_box(end_season, new_gap, player_a, player_b)}
            </div>
          </div>
          {_chart(values, metric, start_season, end_season, player_a, player_b)}
        </div>
        <div class="shift"><span>SHIFT IN STATISTICAL ADVANTAGE</span>
          <strong>{_h(shift)}</strong></div>
        <div class="takeaway"><b>TAKEAWAY · {_h(outcome)}</b>
          <p>{_h(takeaway)}</p></div>
      </div>
    </article>
    """


def _surface_card(metric, surface, values, gaps, player_a, player_b, start_season, end_season):
    old_gap, new_gap = gaps[start_season], gaps[end_season]
    outcome, shift, takeaway = _gap_outcome(old_gap, new_gap, player_a, player_b, metric)
    if metric == "DF%":
        takeaway += " Lower DF% is generally preferable."
    old_leader, old_amount = _advantage_text(old_gap, player_a, player_b)
    new_leader, new_amount = _advantage_text(new_gap, player_a, player_b)
    return f"""
    <article class="surface-card"><div class="surface-head">
      <h3>{_h(metric)}</h3><span>{_h(surface.upper())} COURT</span></div>
      {_detail_table(values, player_a, player_b, start_season, end_season)}
      <div class="surface-advantages">
        <div><span class="mini-label">{start_season} ADVANTAGE</span>
          <strong>{_h(old_leader)}</strong><b>{_h(old_amount)}</b></div>
        <div><span class="mini-label">{end_season} ADVANTAGE</span>
          <strong>{_h(new_leader)}</strong><b>{_h(new_amount)}</b></div>
      </div>
      <div class="surface-shift"><span class="mini-label">SHIFT · {_h(outcome)}</span>
        <strong>{_h(shift)}</strong></div>
      <p class="surface-insight">{_h(takeaway)}</p>
    </article>
    """


def show_comparison_page(start_season=2025, end_season=2026):
    """Display the two-season player comparison dashboard."""
    st.html(STYLES)
    st.html(f"""
    <div class="tmv3"><header class="hero"><div class="hero-inner">
      <div class="hero-top"><span class="hero-eyebrow">TENNIS ANALYTICS · PERFORMANCE EVOLUTION</span>
      <span class="season-tag">{start_season} – {end_season}</span></div>
      <h1>{start_season} vs. {end_season} Comparison</h1>
      <p>Explore individual player development, changing matchup advantages,
      and performance trends across two seasons.</p>
    </div></header></div>
    """)

    player_options = load_comparison_players(start_season, end_season)
    selection_panel = st.container(border=True)
    selection_panel.markdown("**SELECT YOUR PLAYERS**")
    col1, col2 = selection_panel.columns(2)
    with col1:
        player_a = st.selectbox(
            "Player A", options=player_options, index=None,
            placeholder="Start typing a player's name...",
            key="comparison_player_a",
        )
    with col2:
        player_b = st.selectbox(
            "Player B", options=player_options, index=None,
            placeholder="Start typing a player's name...",
            key="comparison_player_b",
        )

    if not (player_a and player_b):
        return
    if player_a == player_b:
        st.warning("Please select two different players.")
        return

    st.html(f"""
    <div class="tmv3"><div class="matchup-heading">
      <div class="eyebrow">PLAYER MATCHUP · SEASON COMPARISON</div>
      <h2>{_h(player_a)} vs {_h(player_b)}</h2>
      <p>Individual Performance &amp; Matchup Evolution · {start_season} vs. {end_season}</p>
    </div></div>
    """)
    st.html('<div class="tmv3">' + _section_heading(
        "01", "PLAYER PERFORMANCE", "Individual Performance Evolution",
        "Seven metrics · player level change across seasons",
    ) + '</div>')
    st.html(_performance_cards(player_a, player_b, start_season, end_season))

    st.html('<div class="tmv3">' + _section_heading(
        "02", "MATCHUP INTELLIGENCE", "Matchup Evolution",
        "Who held the statistical advantage, and how did it change?",
    ) + '</div>')

    summary_cards, detail_panels = [], []
    for idx, metric in enumerate(MATCHUP_METRICS, start=1):
        values, raw_gaps = prepare_matchup_data(
            player_a, player_b, start_season, end_season, metric
        )
        gaps = _adjusted_gaps(raw_gaps, start_season, end_season, metric)
        summary_cards.append(_summary_card(
            metric, gaps[start_season], gaps[end_season],
            start_season, end_season, player_a, player_b,
        ))
        detail_panels.append(_analysis_panel(
            metric, idx, values, gaps,
            player_a, player_b, start_season, end_season,
        ))
    st.html('<div class="tmv3"><div class="summary-grid">' +
            "".join(summary_cards) + '</div>' + "".join(detail_panels) + '</div>')

    st.html('<div class="tmv3">' + _section_heading(
        "03", "COURT-SPECIFIC ANALYSIS", "Surface Analysis",
        "The same three matchup metrics, filtered by court surface",
    ) + '</div>')
    selected_surface = st.selectbox(
        "Select Court Surface", options=["Hard", "Clay", "Grass"],
        key="comparison_surface",
    )
    surface_cards = []
    for metric in MATCHUP_METRICS:
        values, raw_gaps = prepare_matchup_data(
            player_a, player_b, start_season, end_season, metric,
            selected_surface,
        )
        gaps = _adjusted_gaps(raw_gaps, start_season, end_season, metric)
        surface_cards.append(_surface_card(
            metric, selected_surface, values, gaps,
            player_a, player_b, start_season, end_season,
        ))
    st.html('<div class="tmv3"><div class="surface-grid">' +
            "".join(surface_cards) + '</div>' +
            '<p class="footnote">Comparisons use the selected season and surface records. '
            'Missing values are shown as — rather than estimated.</p></div>')

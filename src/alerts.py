from __future__ import annotations
from dataclasses import dataclass
from typing import Literal
from pathlib import Path
import pandas as pd
from dotenv import load_dotenv
from .sql_executor import run_query

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

LOOKBACK_DAYS = 14
Z_THRESHOLD   = 2.0
MIN_TPV_SEG   = 50000


def brl(x):
    if x is None or pd.isna(x):
        return "—"
    try:
        return f"R${x:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    except:
        return str(x)

def pct(x):
    if x is None or pd.isna(x):
        return "—"
    return f"{x:+.1f}%"

def get_max_day():
    q = "SELECT MAX(CAST(day AS DATE)) AS d FROM transactions;"
    return str(run_query(q)["d"].iloc[0])

@dataclass
class DailyKPIs:
    day: str
    tpv: float
    tx: float
    ticket: float
    d1: float | None
    d7: float | None
    d30: float | None
    d1_ticket: float | None
    d7_ticket: float | None
    d30_ticket: float | None

def compute_daily_kpis(today: str) -> DailyKPIs:
    daily = run_query("""
        SELECT CAST(day AS DATE) AS d,
               SUM(amount_transacted) AS tpv,
               SUM(quantity_transactions) AS tx
        FROM transactions
        GROUP BY 1
        ORDER BY 1
    """)
    daily["ticket"] = daily["tpv"] / daily["tx"].replace(0, pd.NA)

    today_dt = pd.to_datetime(today).date()
    base = daily[daily["d"] == pd.to_datetime(today_dt)]

    #usa último dia disponível
    if base.empty:
        today_dt = daily["d"].max().date()
        base = daily[daily["d"] == pd.to_datetime(today_dt)]

    base_row = base.iloc[0]

    def fetch_exact(delta: int):
        d = today_dt - pd.Timedelta(days=delta)
        m = daily[daily["d"] == pd.to_datetime(d)]
        return m.iloc[0] if not m.empty else None

    def delta_pct(cur, ref):
        if ref is None or pd.isna(ref) or ref == 0:
            return None
        return 100 * (cur - ref) / ref

    d1_row  = fetch_exact(1)
    d7_row  = fetch_exact(7)
    d30_row = fetch_exact(30)

    d1  = delta_pct(base_row["tpv"],   d1_row["tpv"]   if d1_row  is not None else None)
    d7  = delta_pct(base_row["tpv"],   d7_row["tpv"]   if d7_row  is not None else None)
    d30 = delta_pct(base_row["tpv"],   d30_row["tpv"]  if d30_row is not None else None)

    tkt = base_row["ticket"]
    d1_tkt  = delta_pct(tkt, d1_row["ticket"]   if d1_row  is not None else None)
    d7_tkt  = delta_pct(tkt, d7_row["ticket"]   if d7_row  is not None else None)
    d30_tkt = delta_pct(tkt, d30_row["ticket"]  if d30_row is not None else None)

    return DailyKPIs(
        day=str(base_row["d"]),
        tpv=float(base_row["tpv"] or 0),
        tx=float(base_row["tx"] or 0),
        ticket=float(tkt or 0),
        d1=d1, d7=d7, d30=d30,
        d1_ticket=d1_tkt, d7_ticket=d7_tkt, d30_ticket=d30_tkt,
    )

# alertas segmentados
def segment_daily(by: Literal["product","payment_method","entity"]) -> pd.DataFrame:
    q = f"""
        SELECT CAST(day AS DATE) AS d,
               {by} AS segment,
               SUM(amount_transacted) AS tpv,
               SUM(quantity_transactions) AS tx
        FROM transactions
        GROUP BY 1, 2
        ORDER BY 1
    """
    return run_query(q)


def zscore_alerts(today: str, by: str) -> pd.DataFrame:
    df = segment_daily(by)
    df["d"] = pd.to_datetime(df["d"])
    today_dt = pd.to_datetime(today)

    hist = df[(df["d"] < today_dt) &
              (df["d"] >= today_dt - pd.Timedelta(days=LOOKBACK_DAYS))]

    if hist.empty:
        hist = df[df["d"] < today_dt]

    today_df = df[df["d"] == today_dt]

    g_hist = hist.groupby("segment", as_index=True).agg(
        mu_tpv=("tpv", "mean"),
        sd_tpv=("tpv", "std"),
        sum_tpv=("tpv", "sum"),
        sum_tx=("tx", "sum")
    )

    g_hist["mu_ticket"] = g_hist.apply(
        lambda r: r["sum_tpv"] / r["sum_tx"] if r["sum_tx"] else pd.NA, axis=1
    )
    g_hist = g_hist.drop(columns=["sum_tpv", "sum_tx"])

    today_agg = today_df.groupby("segment", as_index=True).agg(
        tpv_today=("tpv", "sum"),
        tx_today=("tx", "sum")
    )
    today_agg["ticket_today"] = today_agg.apply(
        lambda r: r["tpv_today"] / r["tx_today"] if r["tx_today"] else pd.NA, axis=1
    )

    out = today_agg.join(g_hist, how="left")
    out["sd_tpv"] = out["sd_tpv"].replace({0: pd.NA})
    out["z_tpv"] = (out["tpv_today"] - out["mu_tpv"]) / out["sd_tpv"]
    out["drop_pct_tpv"] = 100 * (out["tpv_today"] - out["mu_tpv"]) / out["mu_tpv"]
    out["drop_pct_ticket"] = 100 * (out["ticket_today"] - out["mu_ticket"]) / out["mu_ticket"]

    out = out.reset_index().rename(columns={"segment": by})
    return out


def format_alerts(df: pd.DataFrame, by: str) -> list[str]:
    msgs = []
    for _, r in df.iterrows():

        if r["tpv_today"] < MIN_TPV_SEG:
            continue

        cond_z = (pd.notna(r["z_tpv"]) and r["z_tpv"] <= -Z_THRESHOLD)
        cond_pct = (pd.notna(r["drop_pct_tpv"]) and r["drop_pct_tpv"] <= -15)

        if cond_z or cond_pct:
            msgs.append(
                f"[{by}] {r[by]}: "
                f"TPV hoje {brl(r['tpv_today'])} "
                f"(Δ vs média {pct(r['drop_pct_tpv'])}, z={r['z_tpv']:.2f}), "
                f"Ticket {pct(r['drop_pct_ticket'])}."
            )

    return msgs

def run_all_alerts():
    today = get_max_day()
    k = compute_daily_kpis(today)

    print("===== DAILY KPIs =====")
    print(f"Data: {k.day}")
    print(f"TPV: {brl(k.tpv)} | Tx: {int(k.tx):,}".replace(",", ".") +
          f" | Ticket: {brl(k.ticket)}")
    print(f"Δ TPV D-1: {pct(k.d1)} | D-7: {pct(k.d7)} | D-30: {pct(k.d30)}")
    print(f"Δ TKT D-1: {pct(k.d1_ticket)} | D-7: {pct(k.d7_ticket)} | D-30: {pct(k.d30_ticket)}")
    print()

    for by in ("product", "payment_method", "entity"):
        print(f"===== ALERTAS por {by.upper()} =====")
        df = zscore_alerts(today, by)
        msgs = format_alerts(df, by)
        if msgs:
            for m in msgs:
                print("•", m)
        else:
            print("• Nenhum alerta.")
        print()


if __name__ == "__main__":
    run_all_alerts()

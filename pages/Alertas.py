import streamlit as st

from src.alerts import (
    compute_daily_kpis,
    zscore_alerts,
    format_alerts,
    get_max_day,
)
from src.alerts import brl, pct


st.set_page_config(page_title="Alertas — QueryWalk", layout="wide")

st.title("Alertas de Performance")
st.caption("Monitoramento automático de KPIs, TPV e Ticket por segmento.")

# ultimo dia disponivel
today = get_max_day()
st.subheader(f"Data analisada: {today}")

# do dia
k = compute_daily_kpis(today)

kpi1, kpi2, kpi3 = st.columns(3)
kpi1.metric("TPV do dia", brl(k.tpv), pct(k.d1))
kpi2.metric("Transações", f"{int(k.tx):,}".replace(",", "."), pct(k.d7))
kpi3.metric("Avg. Ticket", brl(k.ticket), pct(k.d30_ticket))

exp = st.expander("Detalhamento das variações")
with exp:
    st.write(f"**Δ TPV D-1:** {pct(k.d1)}")
    st.write(f"**Δ TPV D-7:** {pct(k.d7)}")
    st.write(f"**Δ TPV D-30:** {pct(k.d30)}")
    st.write("---")
    st.write(f"**Δ Ticket D-1:** {pct(k.d1_ticket)}")
    st.write(f"**Δ Ticket D-7:** {pct(k.d7_ticket)}")
    st.write(f"**Δ Ticket D-30:** {pct(k.d30_ticket)}")

st.markdown("---")

# segmentacao
segments = {
    "produto": "product",
    "forma de pagamento": "payment_method",
    "entidade (individual/business)": "entity",
}

for title, seg in segments.items():
    st.header(f"Alertas por {title}")

    df = zscore_alerts(today, seg)
    msgs = format_alerts(df, seg)

    if msgs:
        for m in msgs:
            st.error("⚠" + m)
    else:
        st.success("Nenhum alerta detectado.")

    with st.expander("Ver dados brutos"):
        st.dataframe(df)

    st.markdown("---")

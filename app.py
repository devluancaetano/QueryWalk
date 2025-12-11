import streamlit as st
import pandas as pd
from src.nl_to_sql import question_to_sql
from src.sql_executor import run_query
from src.charts import plot_auto
from src.explain import explain

#
st.set_page_config(
    page_title="QueryWalk",
    layout="wide",
    initial_sidebar_state="collapsed",
)

#
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;600&display=swap');

    :root {
      --bg: #0e0f13;
      --panel: #15171c;
      --text: #e7e9ee;
      --muted: #a5adba;
      --accent: #7aa2ff;
      --border: #242731;
    }
    html, body, .stApp { background: var(--bg) !important; color: var(--text); font-family: 'Poppins', sans-serif; }
    .block-container { padding-top: 1rem; padding-bottom: 7.5rem; }

    /* Títulos simples */
    .app-title { font-weight: 600; font-size: 20px; margin: 0 0 4px 0; letter-spacing: .2px; }
    .app-sub   { color: var(--muted); font-size: 13px; margin: 0 0 10px 0; }

    /* Blocos básicos */
    .section { background: var(--panel); border: 1px solid var(--border); border-radius: 10px; padding: 14px; }
    .section h3 { font-size: 14px; font-weight: 600; margin: 0 0 10px 0; }

    /* Input fixo no rodapé */
    .input-bar {
      position: fixed; left: 0; right: 0; bottom: 0; z-index: 9999;
      background: rgba(14,15,19,0.95); border-top: 1px solid var(--border);
      padding: 10px 12px;
    }
    .input-inner {
      max-width: 1000px; margin: 0 auto; background: var(--panel);
      border: 1px solid var(--border); border-radius: 10px; padding: 8px 10px;
    }
    .send-col { display: flex; align-items: center; }
    .send-btn {
      background: var(--accent); border: none; color: white; padding: 8px 14px;
      border-radius: 8px; font-weight: 600; cursor: pointer;
    }

    /* Streamlit "chrome" */
    footer, #MainMenu, header { visibility: hidden; }
    .stCodeBlock { border-radius: 8px; }
    </style>
    """,
    unsafe_allow_html=True,
)

# suporte
def brl(x):
    try:
        return f"R${x:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    except Exception:
        return x

def weekday_name(dow: int) -> str:
    return ["Dom", "Seg", "Ter", "Qua", "Qui", "Sex", "Sáb"][int(dow) % 7]

def render_kpis(df: pd.DataFrame):
    numeric_cols = [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])]
    if not numeric_cols:
        st.caption("Sem colunas numéricas para KPIs.")
        return
    k = numeric_cols[0]
    c1, c2, c3 = st.columns(3)
    c1.metric("Soma", brl(float(df[k].sum())) if pd.notnull(df[k].sum()) else "—")
    c2.metric("Média", brl(float(df[k].mean())) if pd.notnull(df[k].mean()) else "—")
    c3.metric("Linhas", f"{len(df):,}".replace(",", "."))

# estado
ss = st.session_state
ss.setdefault("last_question", "")
ss.setdefault("last_sql", "")
ss.setdefault("last_df", pd.DataFrame())
ss.setdefault("chart_kind", "auto")
ss.setdefault("show_sql", True)

# header
st.markdown('<div class="app-title">QueryWalk — NL→SQL</div>', unsafe_allow_html=True)
st.markdown('<div class="app-sub">Faça perguntas de negócio; eu converto em SQL, executo e explico.</div>', unsafe_allow_html=True)

#
left, mid, right = st.columns([1.8, 1, 1])
with left:
    preset = st.selectbox(
        "Perguntas sugeridas",
        [
            "Qual produto tem maior TPV?",
            "Como o TPV varia por dia da semana?",
            "Quem tem maior Average Ticket: individuals ou businesses?",
            "Qual forma de pagamento tem maior TPV?",
            "Compare TPV por product",
            "Average Ticket por payment_method",
            "Impacto de installments (parcelas) no TPV",
            "TPV por price_tier",
        ],
        index=0,
        label_visibility="collapsed",
    )
with mid:
    ss.show_sql = st.toggle("Mostrar SQL", value=ss.show_sql)
with right:
    ss.chart_kind = st.selectbox("Gráfico", ["auto","bar","line","area","pie"], index=0)

st.divider()

# body
if ss.last_sql or not ss.last_df.empty:
    if ss.show_sql and ss.last_sql:
        with st.container():
            st.markdown('<div class="section"><h3>SQL</h3>', unsafe_allow_html=True)
            st.code(ss.last_sql, language="sql")
            st.markdown("</div>", unsafe_allow_html=True)

    if not ss.last_df.empty:
        with st.container():
            st.markdown('<div class="section"><h3>Resultado</h3>', unsafe_allow_html=True)
            st.dataframe(ss.last_df, use_container_width=True, hide_index=True)
            st.markdown("</div>", unsafe_allow_html=True)

        with st.container():
            st.markdown('<div class="section"><h3>KPIs</h3>', unsafe_allow_html=True)
            render_kpis(ss.last_df)
            st.markdown("</div>", unsafe_allow_html=True)

        with st.container():
            st.markdown('<div class="section"><h3>Visualização</h3>', unsafe_allow_html=True)
            try:
                plot_auto(ss.last_df, kind=ss.chart_kind, title="")
            except Exception as e:
                st.info(f"Não consegui gerar o gráfico automaticamente: {e}")
            st.markdown("</div>", unsafe_allow_html=True)

        with st.container():
            st.markdown('<div class="section"><h3>Explicação</h3>', unsafe_allow_html=True)
            try:
                st.markdown(
                    explain(
                        ss.last_question or "",
                        ss.last_sql or "",
                        ss.last_df.copy(),
                    ),
                    unsafe_allow_html=True,
                )
            except Exception as e:
                st.info(f"Não consegui gerar a explicação: {e}")
            st.markdown("</div>", unsafe_allow_html=True)
else:
    st.markdown(
        '<div class="section"><h3>Bem-vindo</h3><p class="app-sub">Escolha um preset acima ou digite no campo abaixo para começar.</p></div>',
        unsafe_allow_html=True,
    )

# input bar
with st.container():
    st.markdown('<div class="input-bar"><div class="input-inner">', unsafe_allow_html=True)
    with st.form(key="qa_form", clear_on_submit=True):
        qcol1, qcol2 = st.columns([8,1.2])
        with qcol1:
            question = st.text_input("Faça sua pergunta:", value=preset, label_visibility="collapsed")
        with qcol2:
            submitted = st.form_submit_button("Enviar", use_container_width=True)
        if submitted and question.strip():
            try:
                sql = question_to_sql(question)
                df = run_query(sql)

                # Ajustes comuns simples
                if "weekday" in df.columns:
                    try:
                        df["weekday"] = df["weekday"].apply(weekday_name)
                    except Exception:
                        pass
                for col in df.columns:
                    if any(k in col.lower() for k in ["tpv", "amount", "total", "ticket"]):
                        try:
                            df[col] = df[col].astype(float)
                        except Exception:
                            pass

                ss.last_question = question
                ss.last_sql = sql
                ss.last_df = df
                st.rerun()
            except Exception as e:
                st.error(f"Erro ao processar sua pergunta: {e}")
    st.markdown('</div></div>', unsafe_allow_html=True)

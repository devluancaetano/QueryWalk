# QueryWalk

[![CI](https://github.com/devluancaetano/QueryWalk/actions/workflows/ci.yml/badge.svg)](https://github.com/devluancaetano/QueryWalk/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.12-blue)
![Streamlit](https://img.shields.io/badge/UI-Streamlit-ff4b4b)
![DuckDB](https://img.shields.io/badge/DB-DuckDB-fff000)

**Ask business questions in plain language and get SQL, results, charts and an explanation back.**

QueryWalk is a local analytics agent built on a payments-transactions dataset. You type a question
such as *"Which product has the highest TPV?"*. An LLM turns it into SQL, DuckDB runs it, and the
app shows the result as a table, KPIs, an automatic chart and a short written explanation. A second
page watches daily KPIs and flags segments whose volume moves unusually.

![QueryWalk answering "Which product has the highest TPV?"](docs/screenshots/02-sql-and-result.png)

## Features

- **Natural language → SQL**: schema-aware prompts sent to Llama 3 on Groq.
- **Safe execution**: generated SQL runs on a **read-only** DuckDB connection, so the model can never change data.
- **Business KPIs**: TPV (total payment volume) and average ticket, segmented by entity, product, payment method, installments and price tier.
- **Automatic charts**: the chart type (bar, line, area, pie) is chosen from the shape of the result.
- **Performance alerts**: daily TPV, transactions and ticket compared with D-1, D-7 and D-30, plus z-score anomaly detection per segment.

## Architecture

```mermaid
flowchart LR
    U[User question] --> UI[Streamlit UI<br/>app.py]
    UI --> NL[nl_to_sql.py<br/>LLM via Groq]
    NL -->|SQL| EX[sql_executor.py<br/>read-only DuckDB]
    CSV[(Transactions CSV)] -->|etl.py on first run| DB[(cloudwalk.duckdb)]
    EX --> DB
    EX -->|DataFrame| CH[charts.py]
    EX -->|DataFrame| XP[explain.py]
    CH --> UI
    XP --> UI
    DB --> AL[alerts.py<br/>z-score alerts] --> AP[Alerts page]
```

| Module | Responsibility |
|---|---|
| `src/etl.py` | Loads and type-casts the CSV into a `transactions` table |
| `src/nl_to_sql.py` | Prompts the LLM with the schema and cleans the returned SQL |
| `src/sql_executor.py` | Builds the database on first run and executes queries read-only |
| `src/charts.py` | Picks and renders a Plotly chart for any result |
| `src/explain.py` | Writes a short explanation and an automatic insight |
| `src/alerts.py` | Daily KPI deltas and per-segment anomaly detection |

## Getting started

**Requirements:** Python 3.12 and a free [Groq API key](https://console.groq.com/keys).

```bash
git clone https://github.com/devluancaetano/QueryWalk.git
cd QueryWalk
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env        # then paste your GROQ_API_KEY
```

The dataset is not redistributed in this repository. Place your copy at
`data/Operations_analyst_data.csv`. It needs these columns: `day, entity, product, price_tier,
anticipation_method, nitro_or_d0, payment_method, installments, amount_transacted,
quantity_transactions, quantity_of_merchants`.

```bash
streamlit run app.py
```

The DuckDB file is built automatically on the first query. To rebuild it by hand, run `python -m src.etl`.

## Example questions

| Question | Generated SQL |
|---|---|
| Which product has the highest TPV? | `SELECT product, SUM(amount_transacted) AS total FROM transactions GROUP BY product ORDER BY total DESC LIMIT 1;` |
| Compare TPV by product | `SELECT product, SUM(amount_transacted) FROM transactions GROUP BY product;` |
| Average ticket by payment method | `SELECT payment_method, SUM(amount_transacted) / SUM(quantity_transactions) AS avg_ticket FROM transactions GROUP BY payment_method;` *(illustrative)* |

<details>
<summary>More screenshots</summary>

**Home**
![Home](docs/screenshots/01-home.png)

**TPV by product**
![TPV by product](docs/screenshots/03-tpv-by-product.png)

**Performance alerts**
![Alerts](docs/screenshots/04-alerts.png)

</details>

## Running the tests

```bash
pip install -r requirements-dev.txt
python -m pytest
```

The tests cover SQL cleaning, query execution and the read-only guarantee. They also run on every push through GitHub Actions.

## Known limitations and next steps

- Some questions get a reasonable but not ideal SQL. For example, "TPV by weekday" groups by date instead of weekday. Few-shot examples in the prompt would help.
- `explain.py` is template-based. Asking the LLM for a narrative summary of the result would make it richer.
- Alerts are computed for the last day in the dataset, not the current date.

## Built with

Python · Streamlit · DuckDB · Pandas · Plotly · Groq (Llama 3)

---

Developed by **Luan Caetano** as an operations/data analyst case study. AI assistants were used
during development for research and styling support.

import os
import re
from pathlib import Path
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
ENV_PATH = PROJECT_ROOT / ".env"
load_dotenv(ENV_PATH, override=True)

MODELS = ("llama-3.3-70b-versatile", "llama-3.1-8b-instant")

_client = None


def _get_api_key() -> str:
    key = os.getenv("GROQ_API_KEY")
    if not key and ENV_PATH.exists():
        for line in ENV_PATH.read_text(encoding="utf-8").splitlines():
            if line.strip().startswith("GROQ_API_KEY="):
                key = line.split("=", 1)[1].strip()
                break
    if not key:
        raise RuntimeError(
            f"GROQ_API_KEY não encontrado. Verifique {ENV_PATH} ou defina a variável de ambiente."
        )
    return key


def _get_client():
    """Create the Groq client lazily, so importing this module never needs a key."""
    global _client
    if _client is None:
        from groq import Groq

        _client = Groq(api_key=_get_api_key())
    return _client


def clean_sql(text: str) -> str:
    """Strip Markdown code fences and stray whitespace from an LLM answer."""
    text = text.strip()
    match = re.search(r"```(?:sql)?\s*(.*?)```", text, flags=re.DOTALL | re.IGNORECASE)
    if match:
        text = match.group(1)
    return text.strip().rstrip(";").strip() + ";"


SCHEMA = """
Tabela: transactions
Colunas:
- day (TEXT)
- entity (TEXT)
- product (TEXT)
- price_tier (TEXT)
- anticipation_method (TEXT)
- payment_method (TEXT)
- installments (INTEGER)
- amount_transacted (DOUBLE)
- quantity_transactions (INTEGER)
- quantity_of_merchants (INTEGER)
"""

SYSTEM_PROMPT = f"""
Você é um agente especialista em gerar SQL para DuckDB.
Gere apenas SQL puro, sem explicações.
Use o schema abaixo:

{SCHEMA}
"""

def question_to_sql(question: str) -> str:
    client = _get_client()
    last_err = None
    for model in MODELS:
        try:
            resp = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": question},
                ],
                temperature=0,
            )
            return clean_sql(resp.choices[0].message.content)
        except Exception as e:
            last_err = e
    raise last_err


import pandas as pd

def explain(question: str, sql: str, df: pd.DataFrame) -> str:
    """
    Gera explicação simples do SQL + insights do resultado.
    """
    if not sql:
        return "Não foi possível gerar SQL para esta pergunta."

    text = f"### Explicação\nO SQL acima foi gerado a partir da pergunta: **\"{question}\"**.\n\n"
    text += f"Ele utiliza a tabela `transactions` e retorna colunas relevantes para responder a pergunta.\n\n"

    # Detectar métricas
    metrics = []
    for col in df.columns:
        if col.lower() in ("tpv", "amount_transacted", "total", "sum", "valor"):
            metrics.append(col)

    # Insights básicos
    text += "### Insight Automático\n"

    if df.empty:
        text += "Nenhum dado encontrado para esta consulta."
        return text

    # Se tiver só 1 linha
    if len(df) == 1:
        row = df.iloc[0]
        insight = ", ".join(f"{c} = {row[c]}" for c in df.columns)
        text += f"Resultado único encontrado: **{insight}**.\n"
        return text

    # Se tiver dimensão + métrica
    numeric_cols = [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])]
    if len(numeric_cols) >= 1:
        metric = numeric_cols[0]
        top = df.sort_values(metric, ascending=False).iloc[0]
        dim = df.columns[0]

        text += (
            f"O maior valor encontrado está em **{top[dim]}**, "
            f"com **{metric} = {top[metric]:,.2f}**.\n"
        )

    return text

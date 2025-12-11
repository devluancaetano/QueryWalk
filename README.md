# QueryWalk | NL → SQL

## 1. Contexto
Este projeto implementa um agente local capaz de responder perguntas de negócio em linguagem natural usando um modelo de linguagem e um dataset de transações da CloudWalk (CSV).  
O usuário pode perguntar, por exemplo: “Qual produto tem maior TPV?” e receber automaticamente a geração do SQL, execução da consulta, KPIs, visualizações e explicações em texto.

O agente é entregue como uma aplicação web local construída em Python e Streamlit.

---

## 2. Metodologia e Arquitetura

### 2.1 Fluxo Geral
1. O usuário envia uma pergunta em linguagem natural.  
2. O módulo NL → SQL identifica métricas, entidades, segmentos e filtros mencionados.  
3. A pergunta é convertida em uma query SQL válida.  
4. A consulta é executada no banco local.  
5. O resultado é exibido como:
   - tabela de dados  
   - KPIs de negócio (TPV, Average Ticket, contagens)  
   - visualizações automáticas  
   - explicação em linguagem natural  
6. (Opcional) O SQL gerado também é exibido.

---

### 2.2 Arquitetura Geral
![img_23.png](img_23.png)

---

### 2.3 Decisões Técnicas
- Python pela velocidade de prototipação e ecossistema robusto de IA e dados  
- Streamlit para UI simples, rápida e responsiva  
- Pandas + DuckDB/SQLite para consultas analíticas eficientes  
- LLMs (OpenAI ou outros) para conversão NL→SQL e explicações
- ChatGPT 5.1 para suporte ao desenvolvimento, otimização, estilização e entendimento de tópicos não dominados
- Plotly/Altair para gráficos dinâmicos  

---

## 3. Funcionalidades de Negócio Implementadas

### 3.1 NL → SQL (Linguagem Natural para SQL)
O agente interpreta e converte perguntas como:
- “Qual produto tem maior TPV?”  
- “Como o TPV varia por dia da semana?”  
- “Qual segmento tem maior Average Ticket?”

As queries geradas respeitam o schema do dataset original (day, entity, product, price_tier, anticipation_method, nitro_or_d0, payment_method, installments, amount_transacted, quantity_transactions, quantity_of_merchants).

---

### 3.2 KPIs de Negócio

#### TPV (Total Payment Volume)  
`SUM(amount_transacted)`

#### Average Ticket  
`amount_transacted / quantity_transactions`

KPIs exibidos:
- soma  
- média  
- total de linhas  

---

### 3.3 Segmentações Requeridas
O agente suporta segmentações e gráficos por:
- entity (individual, business)  
- product  
- payment_method  

Exemplos:
- “TPV por product”  
- “Average Ticket por payment_method”  

---

### 3.4 Comparações
O sistema oferece comparações como:
- produtos entre si  
- performance entre métodos de pagamento  
- comparação individuals vs businesses  

---

### 3.5 Insights Transacionais

#### Parcelas (Installments)
O agente responde perguntas relacionadas ao impacto das parcelas em:
- TPV  
- quantidade de transações  
- ticket médio  

#### Price Tier
Também permite consultar diferenças de performance por níveis de preço.

---

### 3.6 Recursos Opcionais (Implementados)
- Geração automática de gráficos  
  (bar, line, area, pie e auto)  
- Exibição do SQL gerado  
- Explicação textual automática  

---

## 4. Exemplos de Perguntas e Resultados

### Exemplo 1 — “Qual produto tem maior TPV?”

**SQL gerado (exemplo):**
```sql
SELECT product, SUM(amount_transacted) AS tpv
FROM transactions
GROUP BY product
ORDER BY tpv DESC;
```

### Resultado inclui:
- tabela agrupada  
- KPIs de TPV  
- gráfico automático  
- explicação em linguagem natural  

---

### Exemplo 2 — “Como o TPV varia por dia da semana?”
```sql

SELECT day, SUM(amount_transacted) AS tpv FROM transactions GROUP BY day
```
**Gera:**
- agrupamento por weekday  
- gráfico de linha ou barra  
- explicação textual da variação  

---

## 5. Como Executar o Projeto

### Passo 1 — Instalar dependências
```bash
pip install -r requirements.txt
```
### Passo 2 — Instalar dependências
```bash
streamlit run app.py
```
### Passo 3 - Adicionar o dataset na raiz do projeto
```bash
Operations_analyst_data.csv
```
---
## 6. Módulo Opcional de Automação

O projeto inclui (ou descreve) um módulo opcional de monitoramento diário:

### Relatórios Diários
- Resumo diário de TPV  
- Variação vs D-1, D-7, D-30  

### Alertas Automáticos
Gatilhos quando:
- TPV cai significativamente em relação ao histórico  
- Ticket médio apresenta anomalias  
- Segmentos específicos apresentam queda atípica  

### Exemplos de alertas:
- “O TPV do Produto A caiu –18% vs média de 14 dias; maior queda em payment_method = crédito.”  
- “Average Ticket em businesses subiu +9% vs D-30; principal contribuição: product = POS.”  
---
## 7. Screenshots

### 7.1 Estado Inicial
![img.png](inicial.png)


### 7.2 Qual produto tem o maior TPV? 
Resultado: "pos" com mais de 8M
![img_2.png](img_2.png)
![img_1.png](img_1.png)

### 7.3 Como o TPV varia por dia da semana?
Resultado: gráfico visual da variação. Aqui faltou trazer a perpectiva de dia de semana de fato.

![img_4.png](img_4.png)
![img_3.png](img_3.png)

### 7.4 Quem tem maior Average Ticket: Individual ou Business?
Resultado: PJ. Aqui faltou uma melhor direção para a visualição, i.e, o gráfico.
![img_5.png](img_5.png)
![img_6.png](img_6.png)

### 7.5 Qual forma de pagamento tem maior TPV?
Resultado: "uninformed". 
![img_7.png](img_7.png)
![img_8.png](img_8.png)

### 7.6 Comparação TPV por produto.
Resultado: comparação visual do TPV por produto.
![img_9.png](img_9.png)
![img_10.png](img_10.png)

### 7.7 Average ticket por payment_method
Resultado: ticket médio por cada método de pagamento.
![img_11.png](img_11.png)
![img_12.png](img_12.png)

### 7.8 Impacto de installments (parcelas) no TPV
Resultado: vissualização de o quanto as parcelas impactam no TPV
![img_13.png](img_13.png)
![img_14.png](img_14.png)

### 7.9 TPV por price_tier
Resultado: visualização do PTV por price_tier.
![img_15.png](img_15.png)
![img_16.png](img_16.png)

### 7.10 Pergunta aberta: Qual a soma total transacionado? 
Resultado: Pouco mais de 19,4M. Aqui precisaria revisar input. Pois a pergunta aberta some e permanece uma das opções do menu suspenso, mas ele executa o que foi pedido.
![img_17.png](img_17.png)
![img_18.png](img_18.png)

### 7.11 Sistema de alertas
Resultado: data analisada com sucesso, mas sem alerta gerado em função da data atual.
![img_21.png](img_21.png)
![img_22.png](img_22.png)

### 7.3 Como o TPV varia por dia da semana?

---
## 8. Como o Agente Foi Construído
Pesquisa e estudo para o entendimento básico de alguns tópicos necessários.


### 8.1 Entendimento de Linguagem Natural
O módulo NL→SQL utiliza:
- prompts orientados ao schema  
- templates de agregação  
- detecção automática de métricas, segmentos e filtros  

### 8.2 Execução das Consultas
- Consultas executadas em DuckDB 
- Pandas para transformações adicionais (datas, formatações, tipos numéricos)  

### 8.3 Visualização
- Seleção automática do tipo de gráfico baseada no formato do DataFrame  
- Suporte a:
  - gráficos de barra  
  - gráficos de linha  
  - gráficos de área  
  - gráficos de pizza  

### 8.4 Interface
Interface minimalista construída em Streamlit, com:
- tema escuro  
- input "fixo" no rodapé (estilo chat)  
- seções modulares para:  
  - exibição do SQL gerado  
  - tabela de resultados  
  - KPIs principais  
  - gráficos automáticos  
  - explicação em linguagem natural  

### 9.0 Autoria
Desenvolvido por luan.caetano.camargo@gmail.com
Melhorias podem e devem ser aplicadas, se desejável.
Thaks!


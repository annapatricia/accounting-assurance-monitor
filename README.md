# Accounting Assurance Monitor (AWS-ready) — Python + DQ + KPIs + Anomalies

Mini projeto de assurance contábil focado em qualidade de dados e analytics.
Simula um fluxo comum em ambientes de dados: ingestão de lançamentos (GL entries), validações de assurance, geração de indicadores mensais e detecção simples de anomalias.

## O que este projeto entrega
- **Assurance / Qualidade (DQ):** regras para identificar problemas (campos ausentes, duplicados).
- **Analytics:** KPIs mensais por empresa.
- **IA simples (explicável):** detecção de anomalias baseada em variação mensal de indicadores.
- **Estrutura pronta para AWS (S3 + Athena):** a próxima etapa é executar o mesmo fluxo lendo dados do S3 e consultando com SQL via Athena.

## Entradas e saídas
**Entrada (exemplo):**
- `data/sample_gl_entries.csv`

**Saídas (geradas em runtime):**
- `outputs/dq_issues.csv` — inconsistências encontradas
- `outputs/kpis_monthly.csv` — indicadores mensais
- `outputs/anomalies.csv` — picos/quedas fora do padrão

> Observação: a pasta `outputs/` é ignorada no Git (resultados não versionados).

## Como rodar localmente (Windows / PowerShell)
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python src/run_pipeline.py

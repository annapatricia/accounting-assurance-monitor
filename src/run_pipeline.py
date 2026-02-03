import pandas as pd
from pathlib import Path

def main():
    print("Iniciando pipeline de assurance contábil...")

    # Base do projeto (à prova de erro)
    base_dir = Path(__file__).resolve().parent.parent
    data_path = base_dir / "data" / "sample_gl_entries.csv"
    outputs_dir = base_dir / "outputs"
    outputs_dir.mkdir(exist_ok=True)

    print(f"Lendo arquivo em: {data_path}")
    df = pd.read_csv(data_path)

    # ===== Regras de DQ / Assurance =====
    issues = []

    # 1) date vazio
    mask = df["date"].isna() | (df["date"].astype(str).str.strip() == "")
    for idx in df[mask].index:
        issues.append({"row": int(idx), "rule": "missing_date", "detail": "date is empty"})

    # 2) account vazio
    mask = df["account"].isna() | (df["account"].astype(str).str.strip() == "")
    for idx in df[mask].index:
        issues.append({"row": int(idx), "rule": "missing_account", "detail": "account is empty"})

    # 3) amount vazio
    mask = df["amount"].isna()
    for idx in df[mask].index:
        issues.append({"row": int(idx), "rule": "missing_amount", "detail": "amount is empty"})

    # 4) duplicados (mesma “assinatura” de lançamento)
    dup_cols = ["company", "date", "account", "amount", "description"]
    dup_mask = df.duplicated(subset=dup_cols, keep="first")
    for idx in df[dup_mask].index:
        issues.append({"row": int(idx), "rule": "duplicate_entry", "detail": f"duplicate on {dup_cols}"})

    dq_df = pd.DataFrame(issues).sort_values(["rule", "row"]) if issues else pd.DataFrame(columns=["row","rule","detail"])

    # Salvar output
    out_path = outputs_dir / "dq_issues.csv"
    dq_df.to_csv(out_path, index=False)

    print("\nPrévia dos dados:")
    print(df.head())

    print("\nResumo DQ:")
    print(dq_df["rule"].value_counts(dropna=False) if len(dq_df) else "Sem issues 🎉")

    print(f"\nArquivo gerado: {out_path}")

        # ===== KPIs mensais =====
    df_kpi = df.copy()

    # Converter date para datetime (linhas inválidas viram NaT)
    df_kpi["date"] = pd.to_datetime(df_kpi["date"], errors="coerce")

    # Criar coluna year_month (ex: 2025-02)
    df_kpi["year_month"] = df_kpi["date"].dt.to_period("M").astype(str)

    # Remover linhas sem data (não dá para agregar por mês)
    df_kpi = df_kpi.dropna(subset=["date"])

    kpis = (
        df_kpi
        .groupby(["company", "year_month"], as_index=False)
        .agg(
            total_amount=("amount", "sum"),
            num_entries=("entry_id", "count"),
            avg_amount=("amount", "mean"),
        )
        .sort_values(["company", "year_month"])
    )

    # Variação % mês a mês por empresa
    kpis["pct_change_total_amount"] = (
        kpis.groupby("company")["total_amount"]
            .pct_change() * 100
    ).round(2)

    kpi_path = outputs_dir / "kpis_monthly.csv"
    kpis.to_csv(kpi_path, index=False)

    print("\nKPIs (primeiras linhas):")
    print(kpis.head(10))
    print(f"\nArquivo gerado: {kpi_path}")

        # ===== Anomalias (IA simples) =====
    anomalies = kpis.copy()

    # Preencher NaN com 0 só para facilitar filtro (primeiro mês não tem variação)
    anomalies["pct_change_total_amount"] = anomalies["pct_change_total_amount"].fillna(0)

    # Regras de anomalia (simples e explicáveis)
    anomalies = anomalies[
        (anomalies["pct_change_total_amount"] > 200) |
        (anomalies["pct_change_total_amount"] < -70)
    ].copy()

    anomalies["anomaly_reason"] = anomalies["pct_change_total_amount"].apply(
        lambda x: "spike" if x > 200 else "drop"
    )

    anomaly_path = outputs_dir / "anomalies.csv"
    anomalies.to_csv(anomaly_path, index=False)

    print("\nAnomalias encontradas:")
    print(anomalies if len(anomalies) else "Nenhuma anomalia 🎉")
    print(f"\nArquivo gerado: {anomaly_path}")



if __name__ == "__main__":
    main()


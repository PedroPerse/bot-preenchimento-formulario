from pathlib import Path

import openpyxl

COLUNAS_OBRIGATORIAS = ["cnpj", "razao_social", "logradouro", "numero", "municipio", "uf", "email"]


def ler_empresas(caminho: str) -> list[dict]:
    path = Path(caminho)
    if not path.exists():
        raise FileNotFoundError(f"Planilha não encontrada: {caminho}")

    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    ws = wb.active

    cabecalho = [str(c.value or "").strip().lower() for c in next(ws.iter_rows(min_row=1, max_row=1))]

    ausentes = [col for col in COLUNAS_OBRIGATORIAS if col not in cabecalho]
    if ausentes:
        raise ValueError(f"Colunas obrigatórias ausentes na planilha: {ausentes}")

    empresas = []
    for linha in ws.iter_rows(min_row=2, values_only=True):
        if not any(linha):
            continue
        empresa = {cabecalho[i]: (str(v).strip() if v is not None else "") for i, v in enumerate(linha)}
        empresas.append(empresa)

    wb.close()
    return empresas

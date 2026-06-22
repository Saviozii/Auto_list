import gspread
import unicodedata

from datetime import datetime
from rapidfuzz import process, fuzz
from gspread.utils import rowcol_to_a1

from ler import ler_crachas


# -------------------------
# CONFIG
# -------------------------

MODO_TESTE = False

ARQUIVO_CREDENCIAIS = (
    "aerobic-guide-500015-j1-77d43112edcc.json"
)

PLANILHA_ID = (
    "1n-gBkYy5W2uMG6qIaNN9WHv7gKJbf_MssaPS6aYosjE"
)

NOME_ABA = "Jun"


# -------------------------
# UTILIDADES
# -------------------------

def limpar(texto):

    if not texto:
        return ""

    texto = texto.lower().strip()

    texto = ''.join(
        c for c in unicodedata.normalize('NFD', texto)
        if unicodedata.category(c) != 'Mn'
    )

    return texto


# -------------------------
# GOOGLE SHEETS
# -------------------------

def conectar_planilha():

    gc = gspread.service_account(
        filename=ARQUIVO_CREDENCIAIS
    )

    planilha = gc.open_by_key(PLANILHA_ID)

    return planilha.worksheet(NOME_ABA)


def carregar_dados(aba):

    return aba.get_all_values()


# -------------------------
# DIA ATUAL
# -------------------------

def obter_coluna_do_dia(dados):

    dia = str(datetime.now().day)

    cabecalho = dados[2]

    for indice, valor in enumerate(
        cabecalho,
        start=1
    ):

        if valor == dia:

            print(
                f"Dia atual: {dia}"
            )

            print(
                f"Coluna encontrada: {indice}"
            )

            return indice

    raise Exception(
        f"Dia {dia} não encontrado."
    )


# -------------------------
# ALUNOS
# -------------------------

def carregar_alunos(dados):

    alunos = {}

    for numero_linha, linha in enumerate(
        dados,
        start=1
    ):

        if len(linha) < 2:
            continue

        nome = limpar(linha[1])

        if not nome:
            continue

        if nome in [
            "aluno",
            "foto",
            "...",
            ""
        ]:
            continue

        alunos[nome] = numero_linha

    print(
        f"Alunos carregados: {len(alunos)}"
    )

    return alunos


# -------------------------
# OCR
# -------------------------

def carregar_faltosos():

    faltosos = ler_crachas()

    vistos = set()

    resultado = []

    for aluno in faltosos:

        nome = aluno.get("nome")

        if not nome:
            continue

        nome = limpar(nome)

        if nome in vistos:
            continue

        vistos.add(nome)

        resultado.append(nome)

    print(
        f"Faltosos encontrados: {len(resultado)}"
    )

    return resultado


# -------------------------
# MATCH
# -------------------------

def encontrar_faltosos_na_planilha(
    faltosos,
    alunos
):

    linhas_faltosos = []

    for nome_ocr in faltosos:

        match = process.extractOne(
            nome_ocr,
            alunos.keys(),
            scorer=fuzz.token_set_ratio
        )

        if match is None:
            continue

        nome_planilha, score, _ = match

        print()
        print(
            f"OCR      : {nome_ocr}"
        )
        print(
            f"Planilha : {nome_planilha}"
        )
        print(
            f"Score    : {score}"
        )

        if score < 90:

            print(
                "Ignorado"
            )

            continue

        linha = alunos[nome_planilha]

        linhas_faltosos.append(linha)

    return linhas_faltosos


# -------------------------
# UPDATE
# -------------------------

def marcar_faltas(
    aba,
    linhas,
    coluna_dia
):

    updates = []

    for linha in linhas:

        celula = rowcol_to_a1(
            linha,
            coluna_dia
        )

        updates.append({
            "range": celula,
            "values": [["F"]]
        })

    if not updates:

        print(
            "Nenhuma falta para marcar."
        )
        return

    if MODO_TESTE:

        print()

        print(
            "===== MODO TESTE ====="
        )

        for item in updates:

            print(
                f"Marcaria F em "
                f"{item['range']}"
            )

        return

    aba.batch_update(updates)

    print(
        f"{len(updates)} faltas marcadas."
    )


# -------------------------
# MAIN
# -------------------------

def main():

    aba = conectar_planilha()

    dados = carregar_dados(aba)

    coluna_dia = obter_coluna_do_dia(
        dados
    )

    alunos = carregar_alunos(
        dados
    )

    faltosos = carregar_faltosos()

    linhas = encontrar_faltosos_na_planilha(
        faltosos,
        alunos
    )

    marcar_faltas(
        aba,
        linhas,
        coluna_dia
    )


if __name__ == "__main__":
    main()


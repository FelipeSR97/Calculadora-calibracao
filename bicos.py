"""
Sugestão de bicos de pulverização a partir da base de catálogos (dados/bicos.csv).

A base tem uma linha por fabricante, modelo, pressão:
    fabricante, familia, tipo, angulo, modelo, tamanho, pressao_bar, vazao_l_min, classe_gota

A faixa de pressão considerada para cada modelo é a faixa que aparece
na tabela do próprio catálogo.
"""

import csv
import os
from collections import defaultdict

CAMINHO_PADRAO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dados", "bicos.csv")

# Classes de gota (norma ISO 25358 / ASABE S572), da mais fina para a mais grossa
CLASSES = ["XF", "VF", "F", "M", "C", "VC", "XC", "UC"]
NOMES_CLASSE = {
    "XF": "Extremamente fina", "VF": "Muito fina", "F": "Fina", "M": "Média",
    "C": "Grossa", "VC": "Muito grossa", "XC": "Extremamente grossa", "UC": "Ultra grossa",
}
# Siglas usadas em catálogos nacionais (Magnojet, John Deere)
SIGLAS_PT = {"EF": "XF", "MF": "VF", "F": "F", "M": "M", "G": "C", "MG": "VC", "EG": "XC", "UG": "UC"}

TIPOS_BASICOS = ["Leque padrão", "Leque duplo", "Pré-orifício", "Indução de ar", "Cone"]


def carregar_base(caminho=CAMINHO_PADRAO):
    """Lê o CSV e agrupa as linhas por (fabricante, modelo)."""
    modelos = defaultdict(list)
    info = {}
    with open(caminho, encoding="utf-8") as f:
        for linha in csv.DictReader(f):
            chave = (linha["fabricante"], linha["modelo"])
            modelos[chave].append(
                (float(linha["pressao_bar"]), float(linha["vazao_l_min"]), linha["classe_gota"])
            )
            info[chave] = {k: linha[k] for k in ("fabricante", "familia", "tipo", "angulo", "modelo", "tamanho")}
    for chave in modelos:
        modelos[chave].sort()
    return modelos, info


def normalizar_classe(sigla):
    """Aceita sigla ISO (M, C, VC...) ou nacional (G, MG, EG...)."""
    s = sigla.strip().upper()
    if s in CLASSES:
        return s
    if s in SIGLAS_PT:
        return SIGLAS_PT[s]
    raise ValueError(f"Classe de gota desconhecida: '{sigla}'")


def pressao_para_vazao(tabela, vazao):
    """
    Pressão (bar) em que o bico entrega a vazão pedida, interpolando entre
    os pontos do catálogo pela relação Q² ∝ P.
    Retorna None se a vazão estiver fora da faixa da tabela.
    """
    for (p1, q1, _), (p2, q2, _) in zip(tabela, tabela[1:]):
        if q1 <= vazao <= q2:
            if q2 == q1:
                return p1
            return p1 + (p2 - p1) * (vazao ** 2 - q1 ** 2) / (q2 ** 2 - q1 ** 2)
    return None


def classe_na_pressao(tabela, pressao):
    """Classe de gota do ponto do catálogo mais próximo da pressão."""
    return min(tabela, key=lambda linha: abs(linha[0] - pressao))[2]


def sugerir_bicos(vazao_l_min, pressao_min=None, pressao_max=None, classes=None,
                  tipos=None, fabricantes=None, base=None, limite=None):
    """
    Lista os bicos capazes de entregar a vazão pedida.

    vazao_l_min  -- vazão necessária por bico (L/min)
    pressao_min / pressao_max -- faixa de pressão aceita (bar). Opcional.
    classes      -- lista de classes de gota aceitas (ex.: ["M", "C"]). Opcional.
    tipos        -- lista de textos; o tipo do bico precisa conter algum deles
                    (ex.: ["Indução de ar"]). Opcional.
    fabricantes  -- lista de fabricantes (ex.: ["Jacto", "TeeJet"]). Opcional.

    Retorna uma lista de dicionários ordenada da melhor para a pior opção.
    A ordem favorece bicos que trabalham perto do meio da sua faixa de
    pressão, o que deixa folga para variar a velocidade.
    """
    if vazao_l_min <= 0:
        raise ValueError("'vazao_l_min' deve ser maior que zero")
    modelos, info = base if base else carregar_base()
    classes = {normalizar_classe(c) for c in classes} if classes else None
    tipos = [t.lower() for t in tipos] if tipos else None
    fabricantes = {f.lower() for f in fabricantes} if fabricantes else None

    resultado = []
    for chave, tabela in modelos.items():
        dados = info[chave]
        if fabricantes and dados["fabricante"].lower() not in fabricantes:
            continue
        if tipos and not any(t in dados["tipo"].lower() for t in tipos):
            continue
        p = pressao_para_vazao(tabela, vazao_l_min)
        if p is None:
            continue
        if pressao_min is not None and p < pressao_min:
            continue
        if pressao_max is not None and p > pressao_max:
            continue
        cl = classe_na_pressao(tabela, p)
        if classes and cl not in classes:
            continue
        p_lo, p_hi = tabela[0][0], tabela[-1][0]
        meio = (p_lo + p_hi) / 2
        folga = 1 - abs(p - meio) / ((p_hi - p_lo) / 2) if p_hi > p_lo else 0
        resultado.append({
            **dados,
            "pressao_bar": round(p, 2),
            "pressao_psi": round(p * 14.5038),
            "classe_gota": cl,
            "faixa_bar": (p_lo, p_hi),
            "folga": round(folga, 2),
        })
    resultado.sort(key=lambda r: -r["folga"])
    return resultado[:limite] if limite else resultado


# ---------------------------------------------------------------
# Testes rápidos: rode "python bicos.py" no terminal.
# ---------------------------------------------------------------
if __name__ == "__main__":
    base = carregar_base()
    modelos, info = base
    assert len(modelos) > 500

    # Interpolação: XR11002 a 3 bar = 0,79 L/min -> deve achar ~3 bar
    xr = modelos[("TeeJet", "XR11002")]
    assert abs(pressao_para_vazao(xr, 0.79) - 3.0) < 0.05
    assert pressao_para_vazao(xr, 50) is None

    # 0,8 L/min (100 L/ha, 9,6 km/h, 0,5 m) com gota grossa ou maior, só indução de ar
    s = sugerir_bicos(0.8, classes=["C", "VC"], tipos=["Indução de ar"], base=base)
    assert s and all(r["classe_gota"] in ("C", "VC") for r in s)
    assert all("Indução de ar" in r["tipo"] for r in s)
    assert all(r["faixa_bar"][0] <= r["pressao_bar"] <= r["faixa_bar"][1] for r in s)

    # Filtro de fabricante e de pressão
    s = sugerir_bicos(1.2, pressao_min=2, pressao_max=4, fabricantes=["Jacto"], base=base)
    assert s and all(r["fabricante"] == "Jacto" and 2 <= r["pressao_bar"] <= 4 for r in s)

    # Sigla nacional é aceita
    assert normalizar_classe("mg") == "VC"

    print("Tudo certo!")

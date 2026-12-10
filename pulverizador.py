"""
Calculadora de calibração de pulverizador.

Ferramentas:
    vazao_por_bico        -- vazão necessária no bico (L/min), para escolher o modelo
    pressao_necessaria    -- pressão para atingir a vazão desejada num bico
    taxa_de_aplicacao     -- volume de calda aplicado por hectare (L/ha)
    calda_necessaria      -- volume total de calda para a área (L)
    tanques_necessarios   -- quantos tanques a aplicação vai precisar
    area_tratada_por_hora -- capacidade operacional (ha/h)
    produto_por_tanque    -- quanto de cada produto vai em cada tanque
    uniformidade_bicos    -- média, CV e bicos fora da tolerância
    delta_t               -- condição climática para aplicação
"""

import math
import statistics


def _validar_positivos(**valores):
    """Gera ValueError se algum valor for zero ou negativo."""
    for nome, valor in valores.items():
        if valor <= 0:
            raise ValueError(f"'{nome}' deve ser maior que zero (recebido: {valor})")


def vazao_por_bico(taxa_l_ha, velocidade_km_h, espacamento_m):
    """
    Vazão necessária em cada bico (L/min).

        vazão = taxa (L/ha) x velocidade (km/h) x espaçamento (m) / 600
    """
    _validar_positivos(
        taxa_l_ha=taxa_l_ha,
        velocidade_km_h=velocidade_km_h,
        espacamento_m=espacamento_m,
    )
    return taxa_l_ha * velocidade_km_h * espacamento_m / 600


def pressao_necessaria(vazao_desejada_l_min, vazao_referencia_l_min, pressao_referencia):
    """
    Pressão necessária para o bico entregar a vazão desejada.

    Usa a relação dos bicos hidráulicos: a vazão varia com a raiz quadrada
    da pressão. Logo:

        P2 = P1 x (Q2 / Q1)²

    Os dados de referência (Q1, P1) vêm da tabela do fabricante do bico
    (ex.: bico 110-02 -> 0,8 L/min a 3 bar).
    A pressão sai na mesma unidade da pressão de referência (bar, psi...).
    """
    _validar_positivos(
        vazao_desejada_l_min=vazao_desejada_l_min,
        vazao_referencia_l_min=vazao_referencia_l_min,
        pressao_referencia=pressao_referencia,
    )
    return pressao_referencia * (vazao_desejada_l_min / vazao_referencia_l_min) ** 2


def taxa_de_aplicacao(vazao_l_min, velocidade_km_h, espacamento_m):
    """
    Volume de calda aplicado por hectare (L/ha), a partir da vazão medida no bico.

        taxa = vazão (L/min) x 600 / (velocidade (km/h) x espaçamento (m))
    """
    _validar_positivos(
        vazao_l_min=vazao_l_min,
        velocidade_km_h=velocidade_km_h,
        espacamento_m=espacamento_m,
    )
    return vazao_l_min * 600 / (velocidade_km_h * espacamento_m)


def calda_necessaria(taxa_l_ha, area_ha):
    """
    Volume total de calda para aplicar na área (L).

        calda = taxa (L/ha) x área (ha)
    """
    _validar_positivos(taxa_l_ha=taxa_l_ha, area_ha=area_ha)
    return taxa_l_ha * area_ha


def tanques_necessarios(taxa_l_ha, area_ha, capacidade_tanque_l):
    """
    Quantos tanques são necessários para aplicar na área.

    Retorna um dicionário com:
        calda_total_l    -- volume total de calda (L)
        tanques          -- número de tanques (arredondado para cima)
        volume_ultimo_l  -- volume a preparar no último tanque (L),
                            para não sobrar calda no fim da aplicação
        area_por_tanque_ha -- área que um tanque cheio cobre (ha)
    """
    _validar_positivos(capacidade_tanque_l=capacidade_tanque_l)
    calda_total = calda_necessaria(taxa_l_ha, area_ha)

    # round evita erro de arredondamento do float (ex.: 2.0000000001 virar 3)
    tanques = math.ceil(round(calda_total / capacidade_tanque_l, 6))
    volume_ultimo = calda_total - (tanques - 1) * capacidade_tanque_l

    return {
        "calda_total_l": calda_total,
        "tanques": tanques,
        "volume_ultimo_l": volume_ultimo,
        "area_por_tanque_ha": capacidade_tanque_l / taxa_l_ha,
    }


def area_tratada_por_hora(velocidade_km_h, largura_barra_m, eficiencia=1.0):
    """
    Área tratada por hora (ha/h).

        área/h = velocidade (km/h) x largura da barra (m) / 10 x eficiência

    eficiência: fração do tempo realmente aplicando (0 a 1).
        1.0 = capacidade teórica. No campo, manobras, abastecimento e
        deslocamentos costumam deixar a eficiência entre 0,6 e 0,8.
    """
    _validar_positivos(
        velocidade_km_h=velocidade_km_h,
        largura_barra_m=largura_barra_m,
        eficiencia=eficiencia,
    )
    if eficiencia > 1:
        raise ValueError(f"'eficiencia' deve estar entre 0 e 1 (recebido: {eficiencia})")
    return velocidade_km_h * largura_barra_m / 10 * eficiencia


def produto_por_tanque(produtos, taxa_l_ha, area_ha, capacidade_tanque_l):
    """
    Quanto de cada produto colocar em cada tanque.

    produtos: lista de dicionários, um por produto:
        [{"nome": "Herbicida X", "dose_ha": 2.0, "unidade": "L"}, ...]
        dose_ha = dose do produto comercial por hectare (L/ha ou kg/ha).

    Retorna um dicionário com os dados de tanques_necessarios e, para cada
    produto, a quantidade no tanque cheio, no último tanque e no total.

    Lógica: um tanque cheio cobre (capacidade / taxa) hectares, então leva
    dose x essa área de produto. O último tanque cobre a área que sobra.
    """
    if not produtos:
        raise ValueError("Informe pelo menos um produto")

    tanques = tanques_necessarios(taxa_l_ha, area_ha, capacidade_tanque_l)
    area_tanque_cheio = tanques["area_por_tanque_ha"]
    area_ultimo = tanques["volume_ultimo_l"] / taxa_l_ha

    resultado_produtos = []
    for p in produtos:
        _validar_positivos(dose_ha=p["dose_ha"])
        resultado_produtos.append({
            "nome": p["nome"],
            "unidade": p.get("unidade", "L"),
            "tanque_cheio": p["dose_ha"] * area_tanque_cheio,
            "ultimo_tanque": p["dose_ha"] * area_ultimo,
            "total": p["dose_ha"] * area_ha,
        })

    tanques["produtos"] = resultado_produtos
    return tanques


def uniformidade_bicos(vazoes_l_min, vazao_alvo_l_min=None, tolerancia_pct=10):
    """
    Avalia a uniformidade de vazão entre os bicos da barra.

    vazoes_l_min    -- lista com a vazão medida em cada bico (L/min)
    vazao_alvo_l_min -- vazão nominal/desejada. Se não informada, usa a média.
    tolerancia_pct  -- desvio máximo aceito em relação à referência (padrão 10%)

    Retorna:
        media, desvio_padrao, cv_pct (coeficiente de variação),
        referencia (alvo ou média) e bicos_fora: lista de
        {"bico": nº (começando em 1), "vazao": ..., "desvio_pct": ...}
    """
    if len(vazoes_l_min) < 2:
        raise ValueError("Informe a vazão de pelo menos 2 bicos")
    for i, v in enumerate(vazoes_l_min, start=1):
        if v <= 0:
            raise ValueError(f"Vazão do bico {i} deve ser maior que zero (recebido: {v})")
    _validar_positivos(tolerancia_pct=tolerancia_pct)

    media = statistics.mean(vazoes_l_min)
    desvio = statistics.stdev(vazoes_l_min)
    referencia = vazao_alvo_l_min if vazao_alvo_l_min else media

    bicos_fora = []
    for i, v in enumerate(vazoes_l_min, start=1):
        desvio_pct = (v - referencia) / referencia * 100
        if abs(desvio_pct) > tolerancia_pct:
            bicos_fora.append({"bico": i, "vazao": v, "desvio_pct": desvio_pct})

    return {
        "media": media,
        "desvio_padrao": desvio,
        "cv_pct": desvio / media * 100,
        "referencia": referencia,
        "bicos_fora": bicos_fora,
    }


def temperatura_bulbo_umido(temperatura_c, umidade_pct):
    """
    Temperatura de bulbo úmido (°C) pela equação de Stull (2011).
    Válida para umidade entre 5% e 99% e temperatura entre -20 °C e 50 °C.
    """
    t, ur = temperatura_c, umidade_pct
    return (
        t * math.atan(0.151977 * (ur + 8.313659) ** 0.5)
        + math.atan(t + ur)
        - math.atan(ur - 1.676331)
        + 0.00391838 * ur ** 1.5 * math.atan(0.023101 * ur)
        - 4.686035
    )


def delta_t(temperatura_c, umidade_pct):
    """
    Delta T = temperatura do ar - temperatura de bulbo úmido.
    Indica a taxa de evaporação das gotas e o risco da aplicação.

    Classificação:
        < 2       -> marginal: ar muito úmido, gotas finas ficam em suspensão
                     e podem derivar; atenção a inversão térmica
        2 a 8     -> ideal
        8 a 10    -> marginal: evaporação alta, usar gotas maiores
        > 10      -> impróprio: evaporação excessiva, não aplicar

    Retorna (delta_t, classificacao).
    """
    if not 5 <= umidade_pct <= 99:
        raise ValueError(f"'umidade_pct' deve estar entre 5 e 99 (recebido: {umidade_pct})")
    if not -20 <= temperatura_c <= 50:
        raise ValueError(f"'temperatura_c' deve estar entre -20 e 50 (recebido: {temperatura_c})")

    dt = temperatura_c - temperatura_bulbo_umido(temperatura_c, umidade_pct)

    if dt < 2:
        classe = "Marginal (ar muito úmido, risco de deriva de gotas finas)"
    elif dt <= 8:
        classe = "Ideal para aplicação"
    elif dt <= 10:
        classe = "Marginal (evaporação alta, use gotas maiores)"
    else:
        classe = "Impróprio (evaporação excessiva, não aplicar)"

    return dt, classe


# ---------------------------------------------------------------
# Testes rápidos: rode "python pulverizador.py" no terminal.
# ---------------------------------------------------------------
def _espera_erro(funcao, *args):
    try:
        funcao(*args)
    except ValueError:
        return
    raise AssertionError(f"{funcao.__name__}{args} deveria gerar ValueError")


if __name__ == "__main__":
    # Vazão: 100 L/ha, 10 km/h, bicos a 0,5 m -> 0,833 L/min
    assert round(vazao_por_bico(100, 10, 0.5), 3) == 0.833
    assert round(vazao_por_bico(150, 12, 0.5), 3) == 1.5
    _espera_erro(vazao_por_bico, 100, 0, 0.5)

    # Pressão: bico 0,8 L/min a 3 bar; para 1,2 L/min -> 6,75 bar
    assert round(pressao_necessaria(1.2, 0.8, 3), 2) == 6.75
    assert round(pressao_necessaria(0.4, 0.8, 3), 2) == 0.75
    _espera_erro(pressao_necessaria, 1.2, 0, 3)

    # Taxa: 1,5 L/min, 12 km/h, 0,5 m -> 150 L/ha
    assert round(taxa_de_aplicacao(1.5, 12, 0.5), 1) == 150.0
    _espera_erro(taxa_de_aplicacao, 1.5, 12, -0.5)

    # Calda: 150 L/ha em 40 ha -> 6000 L
    assert calda_necessaria(150, 40) == 6000
    _espera_erro(calda_necessaria, 150, 0)

    # Tanques: 6000 L com tanque de 2500 L -> 3 tanques, último com 1000 L
    t = tanques_necessarios(150, 40, 2500)
    assert t["calda_total_l"] == 6000
    assert t["tanques"] == 3
    assert t["volume_ultimo_l"] == 1000
    assert round(t["area_por_tanque_ha"], 2) == 16.67
    # Divisão exata: 5000 L com tanque de 2500 L -> 2 tanques cheios
    t = tanques_necessarios(125, 40, 2500)
    assert t["tanques"] == 2 and t["volume_ultimo_l"] == 2500
    _espera_erro(tanques_necessarios, 150, 40, 0)

    # Área/hora: 12 km/h, barra de 36 m -> 43,2 ha/h; com 70% de eficiência -> 30,24 ha/h
    assert round(area_tratada_por_hora(12, 36), 2) == 43.2
    assert round(area_tratada_por_hora(12, 36, 0.7), 2) == 30.24
    _espera_erro(area_tratada_por_hora, 12, 36, 1.5)

    # Produto por tanque: 150 L/ha, 40 ha, tanque 2500 L (16,67 ha por tanque)
    # Herbicida 2 L/ha -> 33,33 L no tanque cheio, 13,33 L no último, 80 L no total
    r = produto_por_tanque(
        [{"nome": "Herbicida", "dose_ha": 2, "unidade": "L"},
         {"nome": "Adjuvante", "dose_ha": 0.5, "unidade": "L"}],
        150, 40, 2500,
    )
    herb = r["produtos"][0]
    assert round(herb["tanque_cheio"], 2) == 33.33
    assert round(herb["ultimo_tanque"], 2) == 13.33
    assert round(herb["total"], 2) == 80.0
    # conferência: 2 tanques cheios + último = total
    assert round(2 * herb["tanque_cheio"] + herb["ultimo_tanque"], 6) == 80.0
    _espera_erro(produto_por_tanque, [], 150, 40, 2500)

    # Uniformidade: bico 4 com 0,95 L/min está 18,75% acima do alvo de 0,8
    u = uniformidade_bicos([0.80, 0.82, 0.78, 0.95, 0.81], vazao_alvo_l_min=0.8)
    assert len(u["bicos_fora"]) == 1 and u["bicos_fora"][0]["bico"] == 4
    assert round(u["bicos_fora"][0]["desvio_pct"], 2) == 18.75
    # Sem alvo, usa a média como referência
    u = uniformidade_bicos([0.80, 0.80, 0.80, 0.80])
    assert u["cv_pct"] == 0 and u["bicos_fora"] == []
    _espera_erro(uniformidade_bicos, [0.8])

    # Delta T: 20 °C e 50% -> bulbo úmido ~13,7 °C, delta T ~6,3 (ideal)
    dt, classe = delta_t(20, 50)
    assert round(temperatura_bulbo_umido(20, 50), 1) == 13.7
    assert 6.0 < dt < 6.6 and classe.startswith("Ideal")
    assert delta_t(35, 25)[1].startswith("Impróprio")
    assert delta_t(18, 95)[1].startswith("Marginal (ar")
    _espera_erro(delta_t, 25, 120)

    print("Tudo certo!")

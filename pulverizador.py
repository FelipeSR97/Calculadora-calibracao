"""
Calculadora de calibração de pulverizador.

Ferramentas:
    vazao_por_bico        -- vazão necessária no bico (L/min), para escolher o modelo
    pressao_necessaria    -- pressão para atingir a vazão desejada num bico
    taxa_de_aplicacao     -- volume de calda aplicado por hectare (L/ha)
    calda_necessaria      -- volume total de calda para a área (L)
    tanques_necessarios   -- quantos tanques a aplicação vai precisar
    area_tratada_por_hora -- capacidade operacional (ha/h)
"""

import math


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

    print("Tudo certo!")

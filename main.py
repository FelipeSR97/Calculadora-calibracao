"""
Menu no terminal da calculadora de calibração de pulverizador.

Uso:
    python main.py
"""

from pulverizador import (
    vazao_por_bico,
    pressao_necessaria,
    taxa_de_aplicacao,
    calda_necessaria,
    tanques_necessarios,
    area_tratada_por_hora,
)


def ler_numero(pergunta, opcional=False, padrao=None):
    """Lê um número do teclado. Aceita vírgula ou ponto como separador decimal."""
    while True:
        texto = input(pergunta).strip().replace(",", ".")
        if texto == "" and opcional:
            return padrao
        try:
            return float(texto)
        except ValueError:
            print("  Valor inválido. Digite um número (ex.: 0,5 ou 12).")


def fmt(valor, casas=2):
    """Formata número no padrão brasileiro: 1.234,56"""
    texto = f"{valor:,.{casas}f}"
    return texto.replace(",", "X").replace(".", ",").replace("X", ".")


# ---------------------------------------------------------------
# Uma função por opção do menu
# ---------------------------------------------------------------
def opcao_vazao():
    print("\n--- Vazão por bico ---")
    taxa = ler_numero("Taxa de aplicação desejada (L/ha): ")
    velocidade = ler_numero("Velocidade de trabalho (km/h): ")
    espacamento = ler_numero("Espaçamento entre bicos (m) [ex.: 0,5]: ")
    vazao = vazao_por_bico(taxa, velocidade, espacamento)
    print(f"\n>> Vazão necessária por bico: {fmt(vazao, 3)} L/min")


def opcao_pressao():
    print("\n--- Pressão necessária ---")
    print("Use um ponto de referência da tabela do fabricante do bico.")
    vazao_desejada = ler_numero("Vazão desejada (L/min): ")
    vazao_ref = ler_numero("Vazão de referência do bico (L/min): ")
    pressao_ref = ler_numero("Pressão de referência (bar ou psi): ")
    pressao = pressao_necessaria(vazao_desejada, vazao_ref, pressao_ref)
    print(f"\n>> Pressão necessária: {fmt(pressao)} (mesma unidade da referência)")


def opcao_taxa():
    print("\n--- Taxa de aplicação ---")
    vazao = ler_numero("Vazão medida no bico (L/min): ")
    velocidade = ler_numero("Velocidade de trabalho (km/h): ")
    espacamento = ler_numero("Espaçamento entre bicos (m) [ex.: 0,5]: ")
    taxa = taxa_de_aplicacao(vazao, velocidade, espacamento)
    print(f"\n>> Taxa de aplicação: {fmt(taxa, 1)} L/ha")


def opcao_calda():
    print("\n--- Calda necessária ---")
    taxa = ler_numero("Taxa de aplicação (L/ha): ")
    area = ler_numero("Área a aplicar (ha): ")
    capacidade = ler_numero(
        "Capacidade do tanque (L) [Enter para pular]: ", opcional=True
    )

    if capacidade is None:
        calda = calda_necessaria(taxa, area)
        print(f"\n>> Calda necessária: {fmt(calda, 0)} L")
    else:
        r = tanques_necessarios(taxa, area, capacidade)
        print(f"\n>> Calda necessária: {fmt(r['calda_total_l'], 0)} L")
        print(f">> Tanques: {r['tanques']}")
        if r["tanques"] > 1:
            print(f"   ({r['tanques'] - 1} cheio(s) + último com {fmt(r['volume_ultimo_l'], 0)} L)")
        else:
            print(f"   (preparar {fmt(r['volume_ultimo_l'], 0)} L)")
        print(f">> Área por tanque cheio: {fmt(r['area_por_tanque_ha'])} ha")


def opcao_area_hora():
    print("\n--- Área tratada por hora ---")
    velocidade = ler_numero("Velocidade de trabalho (km/h): ")
    largura = ler_numero("Largura da barra (m): ")
    eficiencia_pct = ler_numero(
        "Eficiência de campo (%) [Enter para 100%, no campo costuma ser 60 a 80]: ",
        opcional=True,
        padrao=100,
    )
    area = area_tratada_por_hora(velocidade, largura, eficiencia_pct / 100)
    print(f"\n>> Área tratada: {fmt(area)} ha/h")


OPCOES = {
    "1": ("Vazão por bico", opcao_vazao),
    "2": ("Pressão necessária", opcao_pressao),
    "3": ("Taxa de aplicação", opcao_taxa),
    "4": ("Calda necessária / tanques", opcao_calda),
    "5": ("Área tratada por hora", opcao_area_hora),
}


def main():
    print("=" * 45)
    print("  CALCULADORA DE CALIBRAÇÃO DE PULVERIZADOR")
    print("=" * 45)

    while True:
        print()
        for chave, (nome, _) in OPCOES.items():
            print(f"  {chave} - {nome}")
        print("  0 - Sair")

        escolha = input("\nEscolha uma opção: ").strip()
        if escolha == "0":
            print("Até mais!")
            break
        if escolha not in OPCOES:
            print("Opção inválida.")
            continue

        _, funcao = OPCOES[escolha]
        try:
            funcao()
        except ValueError as erro:
            print(f"\n!! {erro}")


if __name__ == "__main__":
    main()

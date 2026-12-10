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
    produto_por_tanque,
    uniformidade_bicos,
    delta_t,
)
from bicos import sugerir_bicos, normalizar_classe, NOMES_CLASSE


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


def opcao_produto_tanque():
    print("\n--- Produto por tanque ---")
    taxa = ler_numero("Taxa de aplicação (L/ha): ")
    area = ler_numero("Área a aplicar (ha): ")
    capacidade = ler_numero("Capacidade do tanque (L): ")

    produtos = []
    print("\nCadastre os produtos (Enter no nome para terminar).")
    while True:
        nome = input(f"Produto {len(produtos) + 1} - nome: ").strip()
        if nome == "":
            break
        unidade = input("  Unidade (L ou kg) [Enter = L]: ").strip() or "L"
        dose = ler_numero(f"  Dose ({unidade}/ha): ")
        produtos.append({"nome": nome, "dose_ha": dose, "unidade": unidade})

    r = produto_por_tanque(produtos, taxa, area, capacidade)

    print(f"\n>> Calda total: {fmt(r['calda_total_l'], 0)} L em {r['tanques']} tanque(s)")
    tem_ultimo_diferente = r["tanques"] > 1 and r["volume_ultimo_l"] < capacidade
    for p in r["produtos"]:
        u = p["unidade"]
        print(f"\n   {p['nome']}")
        if r["tanques"] == 1:
            print(f"     Tanque único ({fmt(r['volume_ultimo_l'], 0)} L): {fmt(p['ultimo_tanque'])} {u}")
        else:
            print(f"     Tanque cheio ({fmt(capacidade, 0)} L): {fmt(p['tanque_cheio'])} {u}")
            if tem_ultimo_diferente:
                print(f"     Último tanque ({fmt(r['volume_ultimo_l'], 0)} L): {fmt(p['ultimo_tanque'])} {u}")
        print(f"     Total da aplicação: {fmt(p['total'])} {u}")
    print("\n   Complete cada tanque com água até o volume indicado.")


def opcao_uniformidade():
    print("\n--- Uniformidade dos bicos ---")
    print("Digite a vazão medida em cada bico (L/min). Enter vazio para terminar.")
    vazoes = []
    while True:
        v = ler_numero(f"Bico {len(vazoes) + 1}: ", opcional=True)
        if v is None:
            break
        vazoes.append(v)

    alvo = ler_numero(
        "Vazão nominal do bico (L/min) [Enter para usar a média]: ", opcional=True
    )
    tolerancia = ler_numero("Tolerância (%) [Enter = 10]: ", opcional=True, padrao=10)

    r = uniformidade_bicos(vazoes, alvo, tolerancia)
    ref_nome = "vazão nominal" if alvo else "média"

    print(f"\n>> Média: {fmt(r['media'], 3)} L/min")
    print(f">> Coeficiente de variação: {fmt(r['cv_pct'], 1)}%")
    if not r["bicos_fora"]:
        print(f">> Todos os bicos dentro de ±{fmt(tolerancia, 0)}% da {ref_nome}.")
    else:
        print(f">> Bicos fora de ±{fmt(tolerancia, 0)}% da {ref_nome} ({fmt(r['referencia'], 3)} L/min):")
        for b in r["bicos_fora"]:
            sinal = "+" if b["desvio_pct"] > 0 else ""
            print(f"   Bico {b['bico']}: {fmt(b['vazao'], 3)} L/min ({sinal}{fmt(b['desvio_pct'], 1)}%) -> trocar")


def opcao_delta_t():
    print("\n--- Delta T (condição para aplicação) ---")
    temperatura = ler_numero("Temperatura do ar (°C): ")
    umidade = ler_numero("Umidade relativa (%): ")
    dt, classe = delta_t(temperatura, umidade)
    print(f"\n>> Delta T: {fmt(dt, 1)} °C")
    print(f">> {classe}")
    print("   Referência: 2 a 8 ideal | 8 a 10 ou abaixo de 2 marginal | acima de 10 impróprio")


def opcao_sugestao_bicos():
    print("\n--- Sugestão de bicos ---")
    taxa = ler_numero("Taxa de aplicação (L/ha): ")
    velocidade = ler_numero("Velocidade de trabalho (km/h): ")
    espacamento = ler_numero("Espaçamento entre bicos (m) [Enter = 0,5]: ", opcional=True, padrao=0.5)
    vazao = vazao_por_bico(taxa, velocidade, espacamento)
    print(f"   Vazão necessária por bico: {fmt(vazao, 3)} L/min")

    print("\nClasse de gota desejada (separe por vírgula: F, M, C, VC, XC, UC")
    print("ou as siglas nacionais F, M, G, MG, EG, UG). Enter = qualquer.")
    txt = input("Classes: ").strip()
    classes = [normalizar_classe(c) for c in txt.split(",") if c.strip()] if txt else None

    print("\nTipo de bico: 1 Leque padrão | 2 Leque duplo | 3 Pré-orifício | 4 Indução de ar | 5 Cone")
    txt = input("Tipos (ex.: 3,4) [Enter = todos]: ").strip()
    mapa = {"1": "Leque padrão", "2": "Leque duplo", "3": "Pré-orifício", "4": "Indução de ar", "5": "Cone"}
    tipos = [mapa[t.strip()] for t in txt.split(",") if t.strip() in mapa] if txt else None

    txt = input("Fabricantes (TeeJet, Magnojet, Jacto, John Deere) [Enter = todos]: ").strip()
    fabricantes = [f.strip() for f in txt.split(",") if f.strip()] if txt else None

    p_min = ler_numero("Pressão mínima (bar) [Enter = sem limite]: ", opcional=True)
    p_max = ler_numero("Pressão máxima (bar) [Enter = sem limite]: ", opcional=True)

    lista = sugerir_bicos(vazao, p_min, p_max, classes, tipos, fabricantes, limite=15)
    if not lista:
        print("\n>> Nenhum bico da base atende a esses critérios. Tente afrouxar os filtros.")
        return
    print(f"\n>> {len(lista)} melhores opções (as primeiras trabalham mais perto do meio da faixa de pressão):\n")
    print(f"   {'Fabricante':<11} {'Modelo':<22} {'Tipo':<26} {'Pressão':>11}  Gota")
    for r in lista:
        pressao = f"{fmt(r['pressao_bar'], 1)} bar"
        print(f"   {r['fabricante']:<11} {r['modelo']:<22} {r['tipo']:<26} {pressao:>11}  "
              f"{r['classe_gota']} ({NOMES_CLASSE[r['classe_gota']]})")
    print("\n   Confira sempre a recomendação da bula e o catálogo do fabricante.")


OPCOES = {
    "1": ("Vazão por bico", opcao_vazao),
    "2": ("Pressão necessária", opcao_pressao),
    "3": ("Taxa de aplicação", opcao_taxa),
    "4": ("Calda necessária / tanques", opcao_calda),
    "5": ("Área tratada por hora", opcao_area_hora),
    "6": ("Produto por tanque", opcao_produto_tanque),
    "7": ("Uniformidade dos bicos", opcao_uniformidade),
    "8": ("Delta T (clima para aplicação)", opcao_delta_t),
    "9": ("Sugestão de bicos", opcao_sugestao_bicos),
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

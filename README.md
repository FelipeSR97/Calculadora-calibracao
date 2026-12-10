# Calculadora de Calibração de Pulverizador

Ferramenta de linha de comando em Python para os cálculos do dia a dia na calibração de pulverizadores agrícolas: vazão por bico, pressão de trabalho, taxa de aplicação, volume de calda, número de tanques e capacidade operacional.

Feita para agrônomos, técnicos e operadores que querem conferir a regulagem no campo sem depender de planilha.

## Funcionalidades

| Ferramenta | O que responde |
|---|---|
| **Vazão por bico** | Qual vazão (L/min) cada bico precisa entregar para atingir a taxa desejada. Serve para escolher o modelo de bico. |
| **Pressão necessária** | Qual pressão usar para o bico entregar a vazão desejada, a partir de um ponto da tabela do fabricante. |
| **Taxa de aplicação** | Quantos litros por hectare estão sendo aplicados, a partir da vazão medida no bico. |
| **Calda necessária / tanques** | Volume total de calda para a área e, opcionalmente, quantos tanques serão necessários e quanto preparar no último. |
| **Área tratada por hora** | Capacidade operacional (ha/h), teórica ou considerando a eficiência de campo. |
| **Produto por tanque** | Quanto de cada produto comercial (L ou kg) vai no tanque cheio, no último tanque e no total da aplicação. |
| **Uniformidade dos bicos** | Média, coeficiente de variação e quais bicos estão fora da tolerância (padrão ±10%) e precisam ser trocados. |
| **Delta T** | Condição climática para aplicação a partir da temperatura e da umidade: ideal, marginal ou imprópria. |
| **Sugestão de bicos** | A partir da taxa, velocidade e espaçamento, lista os bicos que entregam a vazão necessária, com a pressão de trabalho e a classe de gota. Filtra por classe de gota, tipo, fabricante e faixa de pressão. |

## Como usar

Requisito: Python 3.8 ou superior. Não há dependências externas.

```bash
git clone https://github.com/FelipeSR97/calculadora-calibracao.git
cd calculadora-calibracao
python main.py
```

### Exemplo

```
=============================================
  CALCULADORA DE CALIBRAÇÃO DE PULVERIZADOR
=============================================

  1 - Vazão por bico
  2 - Pressão necessária
  3 - Taxa de aplicação
  4 - Calda necessária / tanques
  5 - Área tratada por hora
  6 - Produto por tanque
  7 - Uniformidade dos bicos
  8 - Delta T (clima para aplicação)
  9 - Sugestão de bicos
  0 - Sair

Escolha uma opção: 4

--- Calda necessária ---
Taxa de aplicação (L/ha): 150
Área a aplicar (ha): 40
Capacidade do tanque (L) [Enter para pular]: 2500

>> Calda necessária: 6.000 L
>> Tanques: 3
   (2 cheio(s) + último com 1.000 L)
>> Área por tanque cheio: 16,67 ha
```

O programa aceita vírgula ou ponto como separador decimal e mostra os resultados no padrão brasileiro.

### Usando as funções no seu próprio código

```python
from pulverizador import vazao_por_bico, tanques_necessarios

vazao_por_bico(taxa_l_ha=100, velocidade_km_h=10, espacamento_m=0.5)
# 0.833 L/min

tanques_necessarios(taxa_l_ha=150, area_ha=40, capacidade_tanque_l=2500)
# {'calda_total_l': 6000, 'tanques': 3, 'volume_ultimo_l': 1000, 'area_por_tanque_ha': 16.666...}
```

## Fórmulas

| Cálculo | Fórmula | Unidades |
|---|---|---|
| Vazão por bico | `Q = Taxa × V × e / 600` | Q em L/min, Taxa em L/ha, V em km/h, e em m |
| Pressão necessária | `P₂ = P₁ × (Q₂ / Q₁)²` | P na mesma unidade da referência (bar ou psi) |
| Taxa de aplicação | `Taxa = Q × 600 / (V × e)` | Taxa em L/ha |
| Calda necessária | `Calda = Taxa × Área` | Calda em L, Área em ha |
| Área tratada por hora | `Ce = V × L / 10 × Ef` | Ce em ha/h, L = largura da barra em m, Ef = eficiência (0 a 1) |
| Produto por tanque | `Produto = Dose × (Volume do tanque / Taxa)` | Dose em L/ha ou kg/ha |
| Uniformidade | `CV = desvio padrão / média × 100` e `desvio = (Q − Q_ref) / Q_ref × 100` | % |
| Delta T | `ΔT = T − Tbu` | °C; Tbu = temperatura de bulbo úmido (Stull, 2011) |

**Sobre o Delta T:** é a diferença entre a temperatura do ar e a de bulbo úmido, e indica a velocidade de evaporação das gotas.

| Delta T | Condição |
|---|---|
| abaixo de 2 | Marginal: ar muito úmido, gotas finas ficam em suspensão e podem derivar |
| 2 a 8 | Ideal |
| 8 a 10 | Marginal: evaporação alta, usar gotas maiores |
| acima de 10 | Impróprio: não aplicar |

A temperatura de bulbo úmido é calculada pela equação de Stull (2011), válida para umidade entre 5% e 99% e temperatura entre −20 °C e 50 °C. O Delta T não substitui a observação do vento nem a recomendação da bula.

**Sobre a pressão:** em bicos hidráulicos, a vazão varia com a raiz quadrada da pressão. Para dobrar a vazão, é preciso quadruplicar a pressão. Por isso, quando a pressão calculada sai muito fora da faixa recomendada pelo fabricante, o melhor caminho costuma ser trocar o bico, e não a pressão.

**Sobre a eficiência:** a capacidade teórica (eficiência de 100%) considera a máquina aplicando o tempo todo. No campo, manobras, abastecimentos e deslocamentos costumam deixar a eficiência entre 60% e 80%.

## Base de bicos

A sugestão de bicos usa a base `dados/bicos.csv`, com uma linha por fabricante, modelo e pressão:

| Coluna | Conteúdo |
|---|---|
| `fabricante` | TeeJet, Magnojet, Jacto ou John Deere |
| `familia` | Linha do bico (ex.: AIXR, AD-IA, AVI, ULD) |
| `tipo` | Leque padrão, leque duplo, pré-orifício, indução de ar, cone... |
| `angulo` | Ângulo do jato (graus) |
| `modelo` | Código do bico |
| `tamanho` | Tamanho ISO de vazão (015, 02, 025...) ou código do fabricante (cones) |
| `pressao_bar` | Pressão (bar) |
| `vazao_l_min` | Vazão por bico (L/min) |
| `classe_gota` | Classe de gota pela norma ISO 25358 / ASABE S572 (XF, VF, F, M, C, VC, XC, UC) |

São cerca de 650 modelos e 4.700 pontos de pressão. A faixa de pressão de cada modelo é a faixa que aparece na tabela do catálogo. Entre dois pontos, a pressão necessária é interpolada pela relação vazão² ∝ pressão.

Siglas nacionais equivalentes: MF = VF, G = C, MG = VC, EG = XC, UG = UC.

**Fontes:** tabelas dos catálogos de pontas de pulverização da TeeJet, Magnojet, Jacto e John Deere (pontas ULD, LDA, LDX, GAT e HCX). Ficaram de fora os bicos de faixa, defletores, sem barra e de fertilizante. As vazões John Deere dos bicos de leque foram calculadas a partir da vazão a 3 bar, e conferem com as tabelas do catálogo. Parte das tabelas Jacto foi transcrita de imagem: se encontrar alguma divergência, abra uma issue.

Os dados servem como apoio. Confira sempre o catálogo do fabricante e a bula do produto.

## Estrutura do projeto

```
calculadora-calibracao/
├── pulverizador.py   # funções de cálculo e testes
├── bicos.py          # sugestão de bicos a partir da base
├── dados/
│   └── bicos.csv     # base de bicos dos catálogos
├── main.py           # menu interativo no terminal
└── README.md
```

## Testes

Os testes ficam no final de `pulverizador.py` e `bicos.py`. Para rodar:

```bash
python pulverizador.py
python bicos.py
```

Se tudo estiver certo, aparece `Tudo certo!`.

## Próximos passos

- [x] Sugestão de bicos a partir da vazão e da faixa de pressão
- [ ] Aplicativo (interface gráfica)
- [ ] Calibração de plantadeira (sementes por metro e população)
- [ ] Tempo de coleta de volume no bico para conferência no campo
- [ ] Conversão de unidades (alqueire, psi/bar, gal/ac)

## Autor

**Felipe Santos** — Engenheiro Agrônomo, especialista em Mecanização Agrícola e Agricultura de Precisão.

[GitHub](https://github.com/FelipeSR97)

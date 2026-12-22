"""

Módulo responsável pela criação dos gráficos de evolução temporal e histogramas dos dados económicos

"""

from matplotlib.figure import Figure

def grafico_evolucao(dados):
    """

    Cria um gráfico de linhas que representa a evolução temporal da série económica

    """

    figura = Figure(figsize=(8, 4)) 

    eixo = figura.add_subplot(111) # add_subplot() permite criar uma área dentro da figura onde será desenhado o gráfico
     # Primeiro 1: uma linha de gráficos ; Segundo 1: uma coluna de gráficos ; Terceiro 1: primeira posição da figura

    # Representa os valores ao longo do tempo
    eixo.plot(dados["Periodo"], dados["Valor"]) # plot() permite criar um gráfico de linhas

    # Define o título e os nomes dos eixos
    eixo.set_title("Evolução temporal")

    eixo.set_xlabel("Período")

    eixo.set_ylabel(dados["Unidade"].iloc[0])

    # Adiciona uma grelha ao gráfico
    eixo.grid(True) # permite apresentar uma grelha que facilita a leitura dos valores

    # Ajusta a apresentação do gráfico
    figura.tight_layout() # ajusta automaticamente os elementos do gráfico, para que o títulos e as legendas dos eixos ficarem cortados

    return figura

def grafico_histograma(dados):
    """

    Cria um histograma que representa a distribuição dos valores económicos

    """

    figura = Figure(figsize=(8, 4))

    eixo = figura.add_subplot(111)

    # Cria o histograma com 10 intervalos
    eixo.hist( # hist = abreviatura de histograma
        dados["Valor"],
        bins=10, # bins=10: divide os valores em 10 intervalos.
        edgecolor="black" # "dgecolor=""black": coloca um contorno preto nas barras
    )

    # Define o título e os nomes dos eixos
    eixo.set_title("Histograma dos valores")

    eixo.set_xlabel(dados["Unidade"].iloc[0])

    eixo.set_ylabel("Frequência")

    # Ajusta a apresentação do gráfico
    figura.tight_layout()

    return figura
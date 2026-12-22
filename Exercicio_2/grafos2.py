"""

Módulo responsável pela construção, representação e exportação dos grafos do comércio internacional de Portugal

"""

import networkx as nx
import matplotlib.pyplot as plt

def criar_grafo(tabela, tipo, modo):
    """

    Cria um grafo orientado e ponderado das importações ou exportações de Portugal

    """

    grafo = nx.DiGraph() # cria um grafo orientado, onde uma seta aponta de um lado para o outro

    grafo.add_node("Portugal") # coloca portugal como ponto central de partida no mapa

    for indice, linha in tabela.iterrows(): # o ciclo lê a tabela linha a linha e extrai o nome do parceiro comercial para a variável país

        pais = linha["Pais"]

        if modo == "Valor": 

            peso = linha["Valor"] # o peso da seta será o montante do valor

        else:

            peso = linha["Percentagem"] # o peso será a percentagem

        if tipo == "Import":

            grafo.add_edge(pais, "Portugal", weight=peso) # add.edge : cria a seta ; o produto sai do estrangeiro e entra em portugal

        elif tipo == "Export":

            grafo.add_edge("Portugal", pais, weight=peso) # o produto sai de portugal e entra no estrangeiro

    return grafo

def desenhar_grafo(grafo, titulo):
    """
    Representa graficamente o grafo e apresenta os pesos das ligações entre os países.
    """

    figura, eixo = plt.subplots(figsize=(5, 3)) # plt.subplots(): cria uma figura e um eixo para desenhar o grafo
    # figsize=(5, 3): define as dimensões da figura em polegadas

    posicoes = nx.spring_layout(grafo, seed=42, weight=None) # nx.spring_layout(): espalha os países automaticamnte pelo ecrã
    # seed=42 : fixa essa disposição para que o desenho fique sempre na mesma posição

    # Desenhar os países e as setas
    nx.draw(
        grafo,
        posicoes,
        ax=eixo,
        with_labels=True,
        node_color="lightblue",
        node_size=2500,
        font_size=10,
        arrows=True,
        arrowsize=20
    )
    """
    grafo, posicoes, ax=eixo: diz o que desenhar, onde colocar cada ponto e em que área da figura

    with_labels=True, font_size=10: escreve o nome de cada país dentro da bolinha

    node_color="lightblue", node_size=2500: define a cor azul-clara e o tamanho das bolinhas 

    arrows=True, arrowsize=20: ativa as setas nas ligações para mostrar a direção (importação ou exportação) e define o tamanho da ponta da seta
    """

    pesos = nx.get_edge_attributes(grafo, "weight") # vai busvar todos os valores

    nx.draw_networkx_edge_labels( #escreve esses nºs exatamente a meio de cada seta
        grafo,
        posicoes,
        edge_labels=pesos,
        ax=eixo
    )

    eixo.set_title(titulo)

    figura.tight_layout() # ajusta as margens automaticamente  para que nenhum nome ou seta fique cortada nas bordas

    return figura


def exportar_png(figura, nome_ficheiro):
    """

    Guarda a representação gráfica do grafo num ficheiro de imagem PNG

    """

    figura.savefig(
        nome_ficheiro,
        format="png",
        dpi=300, # define uma resolução de 300 pontos por polegada
        bbox_inches="tight" # reduz o espaço vazio desnecessário em redor do grafo.
    )




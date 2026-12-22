"""

Módulo responsável pela leitura, tratamento, filtragem e exportação dos dados do comércio internacional de Portugal

"""

import pandas as pd

def ler_ficheiro(nome_ficheiro):
    """

    Lê um ficheiro Excel ou CSV e devolve os dados através de um DataFrame

    """

    if nome_ficheiro.lower().endswith(".xlsx"):

        dados = pd.read_excel(nome_ficheiro, sheet_name="Partner") # sheet_name=""Partner":	seleciona a folha que contém os dados

    elif nome_ficheiro.lower().endswith(".csv"):

        dados = pd.read_csv(
            nome_ficheiro,
            sep=None, # permite detetar automaticamente o separador do CSV
            engine="python" # utiliza o mecanismo de leitura implementado em Python
        )

    else:

        raise ValueError("Formato de ficheiro inválido!")

    

    return dados # devolve o DataFrame ao programa principal

def tratar_dados(dados, tipo):
    """

    Seleciona as colunas necessárias e uniformiza os dados das importações e exportações

    """

    if tipo == "Import":

        tabela = dados[[
            "Partner Name",
            "Year",
            "Import (US$ Thousand)",
            "Import Partner Share (%)"
        ]].copy() # seleciona apenas as 4 colunas necessárias

    elif tipo == "Export":

        tabela = dados[[
            "Partner Name",
            "Year",
            "Export (US$ Thousand)",
            "Export Partner Share (%)"
        ]].copy()

    else:

        raise ValueError("Tipo de comércio inválido!")

    tabela.columns = [ # altera os nomes das colunas
        "Pais",
        "Ano",
        "Valor",
        "Percentagem"
    ]

    tabela = tabela.dropna() # dropna(): elimina as linhas que possuem valores em falta nas colunas selecionadas

    return tabela

def remover_agregados(tabela):
    """

    Remove os agregados geográficos e os parceiros comerciais não especificados

    """

    agregados = [ # cria uma lista com os paises que não precisamos
        "World",
        "East Asia & Pacific",
        "Europe & Central Asia",
        "Latin America & Caribbean",
        "Middle East, North Africa, Afghanistan & Pakistan",
        "North America",
        "South Asia",
        "Sub-Saharan Africa",
        "Unspecified",
        "Bunkers",
        "Other Asia, nes"
    ]

    tabela = tabela.copy() 

    tabela["Pais"] = tabela["Pais"].str.strip() # str.strip(): remove os espaços no início e no fim dos nome

    tabela = tabela[~tabela["Pais"].isin(agregados)] # isin(agregados): verifica se cada nome pertence à lista de agregados
    # ~ : inverte o resultado da condição

    return tabela

def obter_paises(importacoes, exportacoes):
    """
    Devolve uma lista ordenada dos parceiros comerciais de Portugal
    """

    paises = pd.concat([ # junta os países das importações e das exportações
        importacoes["Pais"],
        exportacoes["Pais"]
    ])

    paises = paises.unique() # elimina os países repetidos

    return sorted(paises) # sorted : ordena os países alfabeticamente

def filtrar_paises(tabela, paises):
    """
    Filtra a tabela de acordo com os países selecionados pelo utilizador.
    """

    tabela_filtrada = tabela[tabela["Pais"].isin(paises)] 

    return tabela_filtrada

def calcular_estatisticas(tabela):
    """
    Calcula as principais estatísticas do comércio internacional dos países selecionados.
    """

    # Verifica se a tabela está vazia
    if tabela.empty:
        return {}

    # Criei um dicionário para armazenar os resultados dos cálculos
    estatisticas = {
        "Numero de paises": tabela["Pais"].nunique(), # nunique(): conta o número de países distintos
        "Total": tabela["Valor"].sum(), 
        "Media": tabela["Valor"].mean(),
        "Maximo": tabela["Valor"].max(),
        "Minimo": tabela["Valor"].min(),
        "Pais com maior valor": tabela.loc[ # loc[]: permite aceder a uma linha e coluna específicas
            tabela["Valor"].idxmax(), "Pais" # idxmax(): identifica o índice da linha com o maior valor
        ],
        "Pais com menor valor": tabela.loc[tabela["Valor"].idxmin(), "Pais" ],# idxmin(): identifica o índice da linha com o menor valor
        "Percentagem total": tabela["Percentagem"].sum()
    }

    return estatisticas

def exportar_txt(estatisticas_importacoes, estatisticas_exportacoes,nome_ficheiro):
    """

    Exporta as estatísticas das importações e exportações para um ficheiro de texto

    """

    with open(nome_ficheiro, "w", encoding="utf-8") as ficheiro: # "w": abre o ficheiro em modo de escrita
    # como usei with, o ficheiro fecha-se sozinho no fim do bloco

        ficheiro.write("COMÉRCIO INTERNACIONAL DE PORTUGAL\n")
        ficheiro.write("Valores em milhares de USD\n\n")

        ficheiro.write("ESTATÍSTICAS DAS IMPORTAÇÕES\n")

        # Percorre e escreve cada estatística
        for chave, valor in estatisticas_importacoes.items(): # items(): pega no dicionário e entrega cada par, um de cada vez
            ficheiro.write(f"{chave}: {valor}\n")

        ficheiro.write("\nESTATÍSTICAS DAS EXPORTAÇÕES\n")

        for chave, valor in estatisticas_exportacoes.items():
            ficheiro.write(f"{chave}: {valor}\n")
       
        #foi feito isto para não ter de escrever várias vezes "ficheiro.write"


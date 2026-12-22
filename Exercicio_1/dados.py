"""

Módulo responsável pela leitura dos ficheiros CSV, tratamento dos dados económicos, cálculo de indicadores estatísticos e exportação dos resultados

"""

import pandas as pd

def ler_csv(nome_ficheiro):
    """

    Lê um ficheiro CSV do Banco de Portugal, organiza as colunas e devolve um DataFrame

    """
    try:
        dados = pd.read_csv(nome_ficheiro, sep=";", encoding="utf-8-sig") # permite ler o ficheiro CSV
    except UnicodeDecodeError:
        dados = pd.read_csv(nome_ficheiro, sep=";", encoding="latin1") 
    
    # sep=";" : os dados estão separados por pontos e vírgulas 

    # Atribui nomes simplificados às colunas
    dados.columns = [
        "Serie",
        "Designacao",
        "Metrica",
        "Unidade",
        "Periodo",
        "Valor",
        "Estado"
    ]

    # Corrige caracteres danificados na designação e na unidade
    dados["Designacao"] = dados["Designacao"].str.replace("pre�os", "preços", regex=False)

    dados["Unidade"] = dados["Unidade"].str.replace("Milh�es", "Milhões", regex=False)

    # Converte o período de referência em data
    dados["Periodo"] = pd.to_datetime(dados["Periodo"])

    # Extrai o ano de cada observação
    dados["Ano"] = dados["Periodo"].dt.year 

    # Converte os valores em números
    dados["Valor"] = pd.to_numeric(dados["Valor"], errors="coerce")
    # errors="coerce": transforma os valores que não podem ser convertidos em valores em falta (NaN)

    # Elimina observações sem data ou valor válido
    dados = dados.dropna(subset=["Periodo", "Valor"]) # dropna : elimina observações que não possuem uma data ou um valor económico válido

    # Ordena os dados por ordem cronológica
    dados = dados.sort_values("Periodo")

    return dados

def calcular_estatisticas(dados):
    """

    Calcula o valor médio, máximo e mínimo dos dados económicos selecionados

    """

    media = dados["Valor"].mean() # mean() : calcula a média aritmética dos valores

    maximo = dados["Valor"].max()

    minimo = dados["Valor"].min()

    estatisticas = {    # para armazenar os resultados, utilizei um dicionário
        "media": media,
        "maximo": maximo,
        "minimo": minimo
    }

    return estatisticas

def listar_series(dados):
    """

    Identifica as diferentes séries económicas disponíveis no ficheiro CSV

    """

    series = dados["Designacao"].unique().tolist() # unique(): obtem os valores distintos dessa coluna, eliminando as repetições
    # tolist(): converte os resultados numa lista

    return series

def selecionar_serie(dados, designacao):
    """

    Seleciona as observações correspondentes à série económica escolhida pelo utilizador

    """

    dados_selecionados = dados[dados["Designacao"] == designacao] # verifica quais as linhas cuja designação corresponde à série selecionada

    return dados_selecionados

def exportar_txt(dados, estatisticas, nome_ficheiro):
    """

    Exporta os indicadores estatísticos e os dados da série económica para um ficheiro de texto

    """
    # with: garante que o ficheiro é fechado automaticamente após a escrita
    with open(nome_ficheiro, "w", encoding="utf-8") as ficheiro: # "w": modo de escrita

        ficheiro.write("ANÁLISE DE DADOS ECONÓMICOS\n") # write() permite escrever texto no ficheiro
        ficheiro.write("==========================\n\n")

        # Identificação da série económica
        ficheiro.write(f"Série: {dados['Designacao'].iloc[0]}\n") # iloc[0] : obtem o 1º elemento da coluna

        ficheiro.write(f"Unidade: {dados['Unidade'].iloc[0]}\n\n")

        # Indicadores estatísticos
        ficheiro.write(f"Valor médio: {estatisticas['media']:.2f}\n") # pelas estatisticas, é possível aceder aos resultados anteriormente calculados

        ficheiro.write(f"Valor máximo: {estatisticas['maximo']:.2f}\n")

        ficheiro.write(f"Valor mínimo: {estatisticas['minimo']:.2f}\n")

        # Dados económicos analisados
        ficheiro.write("\nDADOS ANALISADOS\n\n")

        ficheiro.write(dados[["Periodo", "Valor"]].to_string(index=False)) 
        # seleciona as colunas correspondentes ao período e ao valor económico, convertendo a tabela em texto

    print("Ficheiro TXT exportado com sucesso!")

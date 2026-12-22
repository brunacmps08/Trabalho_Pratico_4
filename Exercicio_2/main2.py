"""

Programa principal da aplicação gráfica de análise do comércio internacional de Portugal

"""

import tkinter as tk
from tkinter import filedialog, messagebox # estamos a importar dois módulos específicos do Tkinter
# filedialog: abre janelas para selecionar ou guardar ficheiros ; messagebox: apresenta pequenas janelas com mensagens destinadas ao utilizador

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg  # FigureCanvasTkAgg funciona como uma ligação entre o Matplotlib e o Tkinter

import matplotlib.pyplot as plt

import dados2
import grafos2


# Variáveis globais

importacoes = None
exportacoes = None

figura_importacoes = None
figura_exportacoes = None

estatisticas_importacoes = {}
estatisticas_exportacoes = {}

def atualizar_lista_paises():
    """
    Atualiza a lista de países disponíveis após a importação dos ficheiros

    """

    if importacoes is None or exportacoes is None:
        return # return sozinho aborta imediatamente da função e sai dela sem executar mais nenhuma linha abaixo

    paises = dados2.obter_paises(importacoes, exportacoes)

    # Elimina os elementos anteriores
    lista_paises.delete(0, tk.END) # tk.END representa o final da lista

    for pais in paises:

        lista_paises.insert(tk.END, pais) 

    """
    O método insert() permite inserir um elemento na lista gráfica

    O 1º argumento indica a posição onde o elemento será inserido

    O 2º argumento indica o elemento que pretendemos inserir

    Ao utilizarmos tk.END, cada novo país é acrescentado ao final da lista

    """

def obter_paises_selecionados():
    """

    Devolve uma lista com os países selecionados pelo utilizador

    """

    indices = lista_paises.curselection() # curselection() devolve um tuplo com os índices dos elementos atualmente selecionados na Listbox

    paises_selecionados = [] # criei uma lista vazia que será utilizada para guardar os nomes dos países

    for indice in indices:

        pais = lista_paises.get(indice) # get() permite obter o conteúdo de uma determinada posição da Listbox (nome do país)

        paises_selecionados.append(pais) # append() acrescenta o país à lista

    return paises_selecionados

def gerar_grafos():
    """
    Gera os grafos das importações e exportações de acordo com os países e o modo selecionados pelo utilizador

    """

    global figura_importacoes, figura_exportacoes
    global estatisticas_importacoes, estatisticas_exportacoes

    if importacoes is None or exportacoes is None:

        messagebox.showwarning("Aviso", "Importe os dois ficheiros primeiro!")

        return

    paises_selecionados = obter_paises_selecionados()

    if not paises_selecionados:

        messagebox.showwarning( "Aviso", "Selecione pelo menos um país!")

        return

    modo_selecionado = modo.get() 

    importacoes_filtradas = dados2.filtrar_paises(importacoes, paises_selecionados)

    exportacoes_filtradas = dados2.filtrar_paises(exportacoes, paises_selecionados)

    grafo_importacoes = grafos2.criar_grafo(
        importacoes_filtradas, # dados dos países selecionados
        "Import", # identifica o tipo de relação comercial
        modo_selecionado # identifica o tipo de peso das ligações
    )

    grafo_exportacoes = grafos2.criar_grafo(
        exportacoes_filtradas,
        "Export",
        modo_selecionado
    )

    # Determinar a unidade de medida

    if modo_selecionado == "Valor": # permite adaptar o título dos grafos à escolha do utilizador
        unidade = "Milhares de USD" # se pedir valores absolutos dá isto
    else:
        unidade = "%" # se pedir em percentagem dá isto

    if figura_importacoes is not None:
        plt.close(figura_importacoes) # fecha a figura anterior no Matplotlib e permite libertar os recursos associados à sua gestão

    if figura_exportacoes is not None:
        plt.close(figura_exportacoes)

    # Desenhar os grafos

    figura_importacoes = grafos2.desenhar_grafo(grafo_importacoes, f"Importações de Portugal ({unidade})")

    figura_exportacoes = grafos2.desenhar_grafo(grafo_exportacoes, f"Exportações de Portugal ({unidade})")

    # Calcular as estatísticas

    estatisticas_importacoes = dados2.calcular_estatisticas(importacoes_filtradas)

    estatisticas_exportacoes = dados2.calcular_estatisticas(exportacoes_filtradas)

    apresentar_grafos()

    apresentar_estatisticas()

def apresentar_grafos():
    """
    Apresenta os grafos das importações e exportações dentro da interface gráfica
    """

    for elemento in frame_grafos.winfo_children(): # winfo_children() devolve a lista com todos os elementos de frame_grafos

        elemento.destroy() # ao usarmos o destroy(), sempre que gerarmos novos grafos, os elementos anteriores serão removidos

    canvas_importacoes = FigureCanvasTkAgg( # FigureCanvasTkAgg adapta uma figura do Matplotlib para que possa ser apresentada numa interface Tkinter
        figura_importacoes,
        master=frame_grafos # coloca o gráfico na "prateleira" certa da janela e permite que seja limpa de uma só vez sempre que atualizas os dados
    )

    canvas_importacoes.draw()

    canvas_importacoes.get_tk_widget().pack( # obtém o elemento gráfico do Tkinter associado ao canvas
        side="left",
        fill="both",
        expand=True
    )

    canvas_exportacoes = FigureCanvasTkAgg(figura_exportacoes, master=frame_grafos)

    canvas_exportacoes.draw()

    canvas_exportacoes.get_tk_widget().pack(
        side="left",
        fill="both",
        expand=True
    )

def formatar_estatisticas(estatisticas, titulo):
    """

    Transforma um dicionário de estatísticas numa cadeia de caracteres formatada para apresentação na interface gráfica

    """

    texto = titulo + "\n" # +, quando utilizado entre cadeias de caracteres, permite juntar os respetivos conteúdos

    texto += "Valores monetários em milhares de USD\n\n" # igual a "texto = texto + "Valores monetários em milhares de USD\n\n""

    # Esta situação pode acontecer pq um país pode ter dados de importações, mas não ter dados de exportações, ou vice-versa
    if not estatisticas:
        return texto + "Não existem dados disponíveis."

    # Percorre o dicionário
    for chave, valor in estatisticas.items(): # items() permite obter simultaneamente as chaves e os valores de um dicionário

        if chave == "Numero de paises":

            texto += f"{chave}: {valor}\n"

        elif chave == "Percentagem total":

            texto += f"{chave}: {valor:.2f}%\n"

        elif isinstance(valor, (int, float)): # isinstance() permite verificar se um determinado objeto pertence a um tipo de dados

            texto += f"{chave}: {valor:.2f}\n"

        else:

            texto += f"{chave}: {valor}\n"

    return texto

def apresentar_estatisticas():
    """

    Atualiza os elementos gráficos com as estatísticas das importações e exportações

    """
    #A função devolve uma cadeia de caracteres, que guardamos na variável texto_importacoes
    texto_importacoes = formatar_estatisticas(estatisticas_importacoes, "ESTATÍSTICAS DAS IMPORTAÇÕES")

    texto_exportacoes = formatar_estatisticas(estatisticas_exportacoes, "ESTATÍSTICAS DAS EXPORTAÇÕES")

    label_estatisticas_importacoes.config(text=texto_importacoes) # config() permite modificar as propriedades de um elemento gráfico que já foi criado

    label_estatisticas_exportacoes.config(text=texto_exportacoes)

def exportar_estatisticas():
    """

    Permite ao utilizador exportar as estatísticas das importações e exportações para um ficheiro TXT

    """

    if not estatisticas_importacoes and not estatisticas_exportacoes:

        messagebox.showwarning( "Aviso", "Gere os grafos primeiro!")

        return

    # Abrir a janela para guardar o ficheiro
    nome_ficheiro = filedialog.asksaveasfilename( # asksaveasfilename: escolher o nome e a localização de um ficheiro a guardar
        title="Guardar estatísticas",
        defaultextension=".txt", # define a extensão que será acrescentada automaticamente caso o utilizador não indique uma extensão
        filetypes=[("Ficheiros TXT", "*.txt")]
    )

    if nome_ficheiro:

        try:

            dados2.exportar_txt(estatisticas_importacoes, estatisticas_exportacoes, nome_ficheiro)

            messagebox.showinfo("Sucesso", "Estatísticas exportadas com sucesso!")

        except Exception as erro:

            messagebox.showerror("Erro", str(erro))

def exportar_grafos():
    """

    Permite exportar os grafos das importações e exportações em formato PNG

    """

    if figura_importacoes is None or figura_exportacoes is None: # verifica se os grafos existem

        messagebox.showwarning("Aviso","Gere os grafos primeiro!")

        return

    nome_importacoes = filedialog.asksaveasfilename(
        title="Guardar grafo das importações",
        initialfile="grafo_importacoes.png", # initialfile define o nome inicial sugerido ao utilizador
        defaultextension=".png",
        filetypes=[("Imagens PNG", "*.png")]
    )

    if nome_importacoes:

        try:

            grafos2.exportar_png(figura_importacoes, nome_importacoes)

            messagebox.showinfo("Sucesso", "Grafo das importações exportado!")

        except Exception as erro:

            messagebox.showerror("Erro", str(erro))

    nome_exportacoes = filedialog.asksaveasfilename(
        title="Guardar grafo das exportações",
        initialfile="grafo_exportacoes.png",
        defaultextension=".png",
        filetypes=[("Imagens PNG", "*.png")]
    )

    if nome_exportacoes:

        try:

            grafos2.exportar_png(figura_exportacoes, nome_exportacoes)

            messagebox.showinfo("Sucesso", "Grafo das exportações exportado!")

        except Exception as erro:

            messagebox.showerror("Erro", str(erro))

def importar_importacoes():
    """

    Permite selecionar e importar um ficheiro com os dados das importações de Portugal

    """

    global importacoes

    nome_ficheiro = filedialog.askopenfilename( # askopenfilename() abre uma janela de seleção de ficheiros
        title="Selecionar ficheiro de importações",
        filetypes=[("Ficheiros Excel", "*.xlsx"), ("Ficheiros CSV", "*.csv")]
    )

    if nome_ficheiro:

        try: #try permite executar um conjunto de instruções que poderão provocar erros

            tabela = dados2.ler_ficheiro(nome_ficheiro)

            tabela = dados2.tratar_dados(tabela, "Import")

            importacoes = dados2.remover_agregados(tabela)

            atualizar_lista_paises()

            messagebox.showinfo("Sucesso","Importações carregadas com sucesso!")

        except Exception as erro: # se der erro dentro do try acontece isto

            messagebox.showerror("Erro", str(erro))

def importar_exportacoes():
    """
    Permite selecionar e importar um ficheiro com os dados das exportações de Portugal.
    """

    global exportacoes

    nome_ficheiro = filedialog.askopenfilename(
        title="Selecionar ficheiro de exportações",
        filetypes=[("Ficheiros Excel", "*.xlsx"),("Ficheiros CSV", "*.csv")]
    )

    if nome_ficheiro:

        try:

            tabela = dados2.ler_ficheiro(nome_ficheiro)

            tabela = dados2.tratar_dados(tabela, "Export")

            exportacoes = dados2.remover_agregados(tabela)

            atualizar_lista_paises()

            messagebox.showinfo("Sucesso", "Exportações carregadas com sucesso!")

        except Exception as erro:

            messagebox.showerror("Erro", str(erro))



# Criação da janela principal

janela = tk.Tk() # Tk() cria a janela principal da aplicação

janela.title("Comércio Internacional de Portugal")

janela.geometry("1200x850") # geometry(): define as dimensões iniciais da janela


# Título da aplicação

titulo = tk.Label(
    janela,
    text="Comércio Internacional de Portugal",
    font=("Arial", 20, "bold")
)

titulo.pack(pady=10) 
"""
pack(): é um gestor de geometria do Tkinter, responsável por organizar os elementos gráficos

O pady=10 adiciona um espaço vertical de 10 píxeis acima e abaixo do título

Se não utilizássemos o pack() , o título seria criado, mas não apareceria na janela

"""
#Criação de frames 

frame_ficheiros = tk.Frame(janela) # foi criado um frame dentro da janela principal
frame_ficheiros.pack(pady=5) # colocamos esse frame na janela, utilizando o método pack()

frame_paises = tk.Frame(janela)
frame_paises.pack(pady=5)

frame_modo = tk.Frame(janela)
frame_modo.pack(pady=5)

frame_grafos = tk.Frame(janela)
frame_grafos.pack(fill="both", expand=True) 

frame_estatisticas = tk.Frame(janela)
frame_estatisticas.pack(pady=5)

frame_botoes = tk.Frame(janela)
frame_botoes.pack(pady=10)


#Criação dos botões

botao_importacoes = tk.Button(
    frame_ficheiros,
    text="Importar importações",
    font=("Arial", 12),
    command=importar_importacoes
)

botao_importacoes.pack(side="left", padx=5)

botao_exportacoes = tk.Button(
    frame_ficheiros,
    text="Importar exportações",
    font=("Arial", 12),
    command=importar_exportacoes
)

botao_exportacoes.pack(side="left", padx=5)

# Listbox é um elemento gráfico que apresenta uma lista de opções e permite selecionar um ou vários elementos

# Seleção dos países

label_paises = tk.Label(
    frame_paises,
    text="Selecionar países:",
    font=("Arial", 12, "bold")
)

label_paises.pack(pady=5)

lista_paises = tk.Listbox( # tk.Listbox() cria uma lista gráfica
    frame_paises,
    selectmode=tk.MULTIPLE,# k.MULTIPLE: permite selecionar vários elementos através de cliques individuais
    width=40,
    height=6,
    exportselection=False # mantém os países selecionados
)

lista_paises.pack(side="left") # coloca a lista no lado esquerdo

# Barra de deslocamento da lista

barra_paises = tk.Scrollbar(
    frame_paises,
    orient="vertical", # define a orientação da barra
    command=lista_paises.yview # yview(): controla a parte da lista que está visível verticalmente
)

barra_paises.pack(side="right", fill="y") 

lista_paises.config(yscrollcommand=barra_paises.set)
"""
config(): permite alterar as propriedades de um elemento gráfico depois de este ter sido criado

yscrollcommand: indica qual a função que deve ser chamada quando a posição vertical da lista é alterada

barra_paises.set: atualiza a posição e o tamanho do indicador da barra de deslocamento

"""

# Variável do modo de representação

# variável que pode ser partilhada pelos dois Radiobutton
modo = tk.StringVar(value="Valor") # é uma classe do Tkinter que permite criar uma variável que armazena cadeias de caracteres e que pode estar associada a elementos gráficos

# Opção de representação em valores absolutos

radio_valor = tk.Radiobutton(
    frame_modo,
    text="Valor absoluto (milhares de USD)",
    variable=modo, # quando o utilizador selecionar esta opção, o Tkinter irá atualizar automaticamente essa variável
    value="Valor", # define o valor que será atribuído à variável modo quando esta opção for selecionada
    font=("Arial", 12) 
)

radio_valor.pack(side="left", padx=5)


# Opção de representação em percentagens

radio_percentagem = tk.Radiobutton(
    frame_modo,
    text="Percentagem (%)",
    variable=modo,
    value="Percentagem",
    font=("Arial", 12)
)

radio_percentagem.pack(side="left", padx=5)

# Botão para gerar os grafos

botao_gerar = tk.Button(
    frame_modo,
    text="Gerar grafos",
    font=("Arial", 12),
    command=gerar_grafos
)

botao_gerar.pack(side="left", padx=10)

# Apresentação das estatísticas das importações

label_estatisticas_importacoes = tk.Label(
    frame_estatisticas,
    text="Estatísticas das importações",
    font=("Arial", 10),
    justify="left" # justify: determina o alinhamento das várias linhas de texto dentro do Label
)

label_estatisticas_importacoes.pack( side="left", padx=20)

# Apresentação das estatísticas das exportações

label_estatisticas_exportacoes = tk.Label(
    frame_estatisticas,
    text="Estatísticas das exportações",
    font=("Arial", 10),
    justify="left"
)

label_estatisticas_exportacoes.pack(side="left", padx=20)

# Botão para exportar as estatísticas

botao_exportar_txt = tk.Button(
    frame_botoes,
    text="Exportar TXT",
    font=("Arial", 12),
    command=exportar_estatisticas
)

botao_exportar_txt.pack(side="left", padx=5)

# Botão para exportar os grafos

botao_exportar_png = tk.Button(
    frame_botoes,
    text="Exportar PNG",
    font=("Arial", 12),
    command=exportar_grafos
)

botao_exportar_png.pack(side="left", padx=5)

# Botão para encerrar a aplicação

botao_sair = tk.Button(
    frame_botoes,
    text="Sair",
    font=("Arial", 12),
    command=janela.destroy
)

botao_sair.pack(side="left", padx=5)


janela.mainloop()
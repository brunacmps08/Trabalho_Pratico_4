"""

Programa principal da aplicação de análise de séries temporais económicas

Responsável pela criação da interface gráfica e pela ligação entre os diferentes módulos

"""

import tkinter as tk

from tkinter import ttk, filedialog, messagebox

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

import dados
import graficos

# Variáveis utilizadas pela aplicação

tabela = None # todos os dados importados do ficheiro CSV

tabela_selecionada = None # dados da série económica escolhida

estatisticas = None # dicionário com a média, o máximo e o mínimo

canvas = None # gráfico atualmente apresentado na janela
# inicialmente, todas as variáveis possuem o valor None, pq ainda não foi importado nenhum ficheiro nem criado nenhum gráfico

# Criação da janela principal

janela = tk.Tk() # cria a janela principal da aplicação

janela.title("Análise de Séries Temporais Económicas") # título

janela.geometry("1000x700") # dimensões iniciais da janela

janela.configure(bg="white") # cor de fundo

# Título da aplicação

titulo = tk.Label(
    janela, # elemento onde será colocado o título 
    text="Análise de Séries Temporais Económicas", 
    font=("Arial", 20, "bold"),
    bg="white"
)

titulo.pack(pady=15) # espaçamento vertical exterior

# Área de seleção da série económica

frame_selecao = tk.Frame(janela, bg="white") # frame : permite agrupar o texto e a lista de seleção

frame_selecao.pack(pady=10) # side="left" permite posicionar os elementos lado a lado ; padx=10 cria um espaçamento horizontal

label_serie = tk.Label(
    frame_selecao,
    text="Série económica:",
    font=("Arial", 12),
    bg="white"
)

label_serie.pack(side="left", padx=10)

combo_series = ttk.Combobox(
    frame_selecao,
    width=75, 
    state="readonly" # state="readonly" impede que o utilizador escreva uma série económica inexistente, permitindo apenas selecionar uma das opções disponíveis
)

combo_series.pack(side="left", padx=10)

# Área dos indicadores estatísticos

frame_estatisticas = tk.Frame(janela, bg="white")

frame_estatisticas.pack(pady=15)

# Valor médio

label_media = tk.Label(
    frame_estatisticas,
    text="Valor médio: ---",
    font=("Arial", 14),
    bg="white"
)

label_media.pack(side="left", padx=25)

# Valor máximo

label_maximo = tk.Label(
    frame_estatisticas,
    text="Valor máximo: ---",
    font=("Arial", 14),
    bg="white"
)

label_maximo.pack(side="left", padx=25)

# Valor mínimo

label_minimo = tk.Label(
    frame_estatisticas,
    text="Valor mínimo: ---",
    font=("Arial", 14),
    bg="white"
)

label_minimo.pack(side="left", padx=25)

# Área de apresentação dos gráficos

frame_grafico = tk.Frame(janela, bg="white")

frame_grafico.pack(
    fill="both",
    expand=True,
    padx=20,
    pady=10
)

# Área dos botões

frame_botoes = tk.Frame(janela, bg="white")

frame_botoes.pack(pady=15)

def importar_csv():
    """

    Permite selecionar um ficheiro CSV, importar os dados económicos e preencher a lista de séries disponíveis

    """

    global tabela # permite modificar, dentro da função, a variável tabela

    nome_ficheiro = filedialog.askopenfilename( # askopenfilename(): abre uma janela que permite procurar e selecionar um ficheiro existente no computador
        title="Selecionar ficheiro CSV",
        filetypes=[("Ficheiros CSV", "*.csv")]
    )

    if nome_ficheiro != "": # Caso o utilizador feche a janela sem selecionar nenhum ficheiro, a função devolve ""

        tabela = dados.ler_csv(nome_ficheiro) 

        series = dados.listar_series(tabela)
        # obtém a lista de séries económicas existentes no ficheiro e coloca essas opções na lista 
        combo_series["values"] = series

        if len(series) > 0:

            combo_series.current(0) # current(0) seleciona a primeira série da lista

            atualizar_serie()

        else:

            messagebox.showwarning(
                "Aviso",
                "O ficheiro não contém séries válidas!"
            )

def atualizar_serie(event=None): # = None acaba por tornar event opcional
    """

    event=none : permite que esta função funcione tanto quando o utilizador clica e escolhe algo do menu (Combobox), como quando eu a chamo 
    manualmente no código sem passar nenhum evento

    Seleciona os dados da série económica escolhida, calcula os indicadores estatísticos e atualiza a informação apresentada na interface gráfica

    """

    global tabela_selecionada
    global estatisticas

    if tabela is not None: # verifica se já foi importado algum ficheiro CSV

        serie_escolhida = combo_series.get() # get(): obtem a opção atualmente selecionada na Combobox

        tabela_selecionada = dados.selecionar_serie(tabela, serie_escolhida) # seleciona apenas as observações correspondentes à série económica escolhida

        if not tabela_selecionada.empty: # verifica se a tabela selecionada contém dados

            estatisticas = dados.calcular_estatisticas(tabela_selecionada) # chama a função responsável pelo cálculo da média, do máximo e do mínimo

            # Atualização dos elementos gráficos

            label_media.config(text=f"Valor médio: {estatisticas['media']:.2f}") # config(): permite modificar as propriedades de um elemento gráfico já existente

            label_maximo.config(text=f"Valor máximo: {estatisticas['maximo']:.2f}")

            label_minimo.config(text=f"Valor mínimo: {estatisticas['minimo']:.2f}")

            mostrar_evolucao()

def apresentar_grafico(figura):
    """

    Apresenta uma figura do Matplotlib dentro da interface gráfica do Tkinter

    """

    global canvas

    # Elimina o gráfico anterior
    if canvas is not None:

        canvas.get_tk_widget().destroy() # destroy(): elimina o elemento gráfico anterior

    # Cria o novo gráfico
    canvas = FigureCanvasTkAgg(figura, master=frame_grafico)
    """

    FigureCanvasTkAgg: é o adaptador que traduz o gráfico Matplotlib para algo que o Tkinter consiga exibir

    figura: é o grafico em si que eu criei anteriormente noMatplotlib

    master=frame_grafico : diz ao python em que zona(frame) da janela o gráfico vai guardado

    """

    canvas.draw() 

    canvas.get_tk_widget().pack(fill="both", expand=True) # pack : coloca o gráfico visivel no ecrã
    """

    fill="both" e expand=True: fazem com que o gráfico estique tanto na horizontal como na vertical para preencher todo o espaço disponível
    dentro  do frame_grafico, acompanhando o tamanho da janela se o utilizador a redimensionar

    """

def mostrar_evolucao():
    """
    Cria e apresenta o gráfico de evolução temporal da série económica selecionada.
    """

    if tabela_selecionada is None or tabela_selecionada.empty:

        messagebox.showwarning("Aviso","Importe primeiro um ficheiro CSV!")

    else:

        figura = graficos.grafico_evolucao(tabela_selecionada)

        apresentar_grafico(figura)

def mostrar_histograma():
    """
    Cria e apresenta o histograma da série económica selecionada.
    """
    # mesma coisa mas para o histograma
    if tabela_selecionada is None or tabela_selecionada.empty:

        messagebox.showwarning("Aviso","Importe primeiro um ficheiro CSV!")

    else:

        figura = graficos.grafico_histograma(tabela_selecionada)

        apresentar_grafico(figura)

# Cria a função de exportação dos resultados

def exportar_resultados():
    """

    Permite guardar os resultados da análise da série económica num ficheiro TXT

    """

    if tabela_selecionada is None or tabela_selecionada.empty:

        messagebox.showwarning("Aviso", "Importe primeiro um ficheiro CSV!")

    else:

        nome_ficheiro = filedialog.asksaveasfilename( 
            title="Guardar resultados",
            defaultextension=".txt",
            filetypes=[("Ficheiros TXT", "*.txt")]
        )
        """

        filedialog.asksaveasfilename: abre a janela para escolher a pasta e escrever o nome do ficheiro

        defaultextension=".txt": se o utilizador escrever relatorio sem extensão, o python acrescenta .txt automaticamente

        filetypes : filtra a janela para mostrar e guardar apenas no formato de ficheiros de texto *.txt

        """

        if nome_ficheiro != "":

            dados.exportar_txt(tabela_selecionada, estatisticas, nome_ficheiro)

            messagebox.showinfo("Sucesso","Resultados exportados com sucesso!")

# Associar a Combobox à função de atualização

combo_series.bind( "<<ComboboxSelected>>", atualizar_serie)

"""
bind(): permite associar um acontecimento da interface gráfica a uma determinada função

<<ComboboxSelected>>: ocorre quando o utilizador seleciona uma opção na lista

Sempre que isso acontecer, a função atualizar_serie() será executada automaticamente. Consequentemente, serão atualizados 
os três indicadores estatísticos e o gráfico de evolução temporal

"""
# Cria o botão de importar

botao_importar = tk.Button(
    frame_botoes,
    text="Importar CSV",
    font=("Arial", 12),
    command=importar_csv # função executada quando o botão é pressionado
)

botao_importar.pack(side="left", padx=5) # posiciona o botão encostado à esquerda e cria uma pequena margem horizontal à volta dele

# Botão de evolução temporal

botao_evolucao = tk.Button(
    frame_botoes,
    text="Evolução temporal",
    font=("Arial", 12),
    command=mostrar_evolucao
)

botao_evolucao.pack(side="left", padx=5)

# Botão do histograma

botao_histograma = tk.Button(
    frame_botoes,
    text="Histograma",
    font=("Arial", 12),
    command=mostrar_histograma
)

botao_histograma.pack(side="left", padx=5)

# Botão de exportação dos resultados

botao_exportar = tk.Button(
    frame_botoes,
    text="Exportar TXT",
    font=("Arial", 12),
    command=exportar_resultados
)

botao_exportar.pack(side="left", padx=5)

# Botão para sair da aplicação

botao_sair = tk.Button(
    frame_botoes,
    text="Sair",
    font=("Arial", 12),
    command=janela.destroy
)

botao_sair.pack(side="left", padx=5)



janela.mainloop()
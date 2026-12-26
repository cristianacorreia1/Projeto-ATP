"""Interface gráfica do simulador de laboratório."""
import FreeSimpleGUI as sg #importamos a biblioteca da interface 
import json #guarda e carrega configurações
import glob #procura os ficheiros dos gráficos 
import os #consulta informações sobre os ficheiros
import time #momento em que a simulação começa

#nas próximas linhas estamos importanto ficheiros ja existentes do motor (internos)
import motor_simulacao as motor
import analise
import graficos

DISTRIBUICOES = ["normal", "exponential", "uniform"] #lista usada paracriar a caixa de seleção da janela
GRAFICOS = {
    "Fila": "fila.png",
    "Ocupação": "ocupacao.png",
    "Esperas": "esperas.png",
    "Gargalos": "gargalos.png"
}
NUM_CARTOES = 12 #espaços disponíveis para apresentar os resultados 


def cria_cartao_kpi(i): #i vai ser o número de cartões 
    return sg.Frame("Indicador", [
        [sg.Text("--", key=f"-KPI-{i}-", size=(21, 1),
                 font=("Arial", 16, "bold"), justification="center")]
    ], key=f"-MOLDURA-{i}-", element_justification="center") 
#sg.Frame .  cria a moldura
# """--"""	: Texto inicial
# key	: Identificador do elemento
# size=(21, 1):	Largura de 21 caracteres e altura de uma linha
# """Arial"""	: Tipo de letra
# 16 :	Tamanho da letra
# """bold"""	: Negrito
# "justification=""center""" : 	Texto centralizado
#key=f"-KPI-{i}-" : identificador de cada cartão
# key=f"-MOLDURA-{i}-", element_justification="center")  : atribui uma chave a moldura e centraliza todos os elementos nella 

def criar_janela():
    sg.theme("LightBlue")
    config = motor.PADRAO

    # A coluna da esquerda contém os parâmetros do laboratório.
    formulario = [
        [sg.Text("Configuração do laboratório", font=("Arial", 14, "bold"))],
        [sg.Text("Chegadas (amostras/hora)", size=(30, 1)),
         sg.InputText(str(config["lambda_rate"])#converte os valores em texto, key="-LAMBDA-"#identificador, size=(13, 1))]#caixa onde o utilizador pode escrever,
        [sg.Text("Número de analisadores", size=(30, 1)),
         sg.InputText(str(config["num_maquinas"]), key="-MAQUINAS-", size=(13, 1))],
        [sg.Text("Distribuição de serviço", size=(30, 1)),
         sg.Combo#opçao de uma lista(DISTRIBUICOES, default_value#opção incial =config["service_distribution"],
                  key="-DISTRIB-", readonly=True #impede o utilizador de escrever uma opção diferente das disponíveis, size=(13, 1))],
        [sg.Text("Tempo médio de análise (min)", size=(30, 1)),
         sg.InputText(str(config["mean_service_time"]), key="-MEDIA_SERV-", size=(13, 1))],
        [sg.Text("Desvio-padrão (min)", size=(30, 1)),
         sg.InputText(str(config["service_std_dev"]), key="-DESVIO-", size=(13, 1))],
        [sg.Text("Duração da simulação (min)", size=(30, 1)),
         sg.InputText(str(config["simulation_time"]), key="-TEMPO_SIM-", size=(13, 1))],
        [sg.Text("Processar fila após o fecho", size=(30, 1)),
         sg.Checkbox("Sim", default=config["drain_queue"], key="-DRAIN-")],
        [sg.Text("Semente (opcional)", size=(30, 1)),
         sg.InputText("42", key="-SEMENTE-", size=(13, 1))],
        [sg.HorizontalSeparator()],
        [sg.Button("Simular", key="-START-"), sg.Button("Limpar", key="-LIMPAR-")],
        [sg.Button("Carregar perfil", key="-CARREGAR-"),
         sg.Button("Gravar perfil", key="-GRAVAR-")],
        [sg.Button("Sair", key="-EXIT-")]
    ]

    # Cartões para as métricas calculadas pelo motor.
    indicadores = [[sg.Text("Dashboard de desempenho", font=("Arial", 14, "bold"))]]
    for i in range(0, NUM_CARTOES, 3):
        indicadores.append([cria_cartao_kpi(i), cria_cartao_kpi(i+1),
                            cria_cartao_kpi(i+2)])
    indicadores += [
        [sg.Text("Analisadores")],
        [sg.Multiline("", key="-ANALISADORES-", size=(78, 6), disabled=True)]
    ]
#O += acrescenta novos elementos à lista que já existe.
#O sg.Multiline() cria uma caixa de texto com várias linhas.
#- "" — começa vazia.
#- key="-ANALISADORES-" — identificador da caixa.
#- size=(78, 6) — largura de 78 caracteres e altura de seis linhas.
#- disabled=True — impede que o utilizador escreva nessa caixa.
    # Tabela de amostras, como no exemplo da secção 7.5 da aula.
    
    cabecalhos = ["ID", "Chegada (min)", "Início (min)", "Saída (min)",
                  "Espera (min)", "Duração (min)", "Analisador"] #nome das colunas
    tabela = sg.Table(values=[], headings=cabecalhos,
                      key="-TABELA_AMOSTRAS-", num_rows=15,
                      auto_size_columns=False, col_widths=[9, 13, 12, 12, 13, 13, 11],
                      justification="center", display_row_numbers=False)
#values=[]	: A tabela começa vazia.
#headings=cabecalhos: Utiliza os nomes das colunas definidos anteriormente.
#key:	Identifica a tabela.
#num_rows=15:	Mostra até 15 linhas de cada vez.
#auto_size_columns=False:	Desativa a largura automática das colunas.
#col_widths:	Define a largura de cada coluna.
#"justification=""center"""	:Centraliza o conteúdo.
#display_row_numbers=False:	Não mostra a numeração automática das linhas.
   
        separadores = [sg.Tab("Indicadores", indicadores),
                   sg.Tab("Amostras", [[tabela]])]
    for titulo in GRAFICOS:
        nome = GRAFICOS[titulo]
        # A coluna permite consultar imagens maiores através de barras de deslocamento.
        coluna = sg.Column([[sg.Image(key="-" + nome + "-", visible=False)]],
                           size=(740, 460), scrollable=True,
                           key="-COL-" + nome + "-")
        separadores.append(sg.Tab(titulo, [[coluna]])) #novo separador por cada gráfico

   #juntamos tudo 
               layout = [
        [sg.Text("Laboratório de Análises Clínicas", font=("Arial", 20, "bold"))],
        [sg.HorizontalSeparator()],
        [sg.Column(formulario, vertical_alignment="top"), sg.TabGroup([separadores])],
        [sg.Text("Pronto.", key="-STATUS-", size=(100, 1))]
    ]
    return sg.Window("Laboratório Clínico", layout, resizable=True, finalize=True)


def ler_config(values):
    # Os valores escritos nos campos de texto chegam como strings.
    # É necessário convertê-los para números antes da simulação.
    config = dict(motor.PADRAO)
#- motor.PADRAO contém as configurações predefinidas da simulação.
#- dict() cria uma cópia desse dicionário.
#- config guarda essa cópia, permitindo alterar os valores sem modificar diretamente o dicionário original.
    config["lambda_rate"] = float(values["-LAMBDA-"].replace(",", "."))
    #O resultado deixa de ser uma string e passa a ser um número decimal.
    config["num_maquinas"] = int(values["-MAQUINAS-"])
    config["service_distribution"] = values["-DISTRIB-"]
    config["mean_service_time"] = float(values["-MEDIA_SERV-"].replace(",", "."))
    config["service_std_dev"] = float(values["-DESVIO-"].replace(",", "."))
    config["simulation_time"] = float(values["-TEMPO_SIM-"].replace(",", "."))
    config["drain_queue"] = values["-DRAIN-"]
    Como este campo é uma checkbox, o valor recebido é booleano:
#- True — esvaziar a fila após terminar o período de simulação.
#- False — não esvaziar a fila.

    for chave in ["lambda_rate", "num_maquinas", "mean_service_time", "simulation_time"]:
        if not 0 < config[chave] < float("inf) #numero introduzido é positivo e não é infinito
            raise ValueError("Os valores de chegadas, máquinas, média e duração devem ser positivos.")
   #com print, o programa apresenta a mensagem porém continua o programa, por isso usanos raise 
    if not 0 <= config["service_std_dev"] < float("inf"):
        raise ValueError("O desvio-padrão tem de ser maior ou igual a zero.")
    if config["service_distribution"] not in DISTRIBUICOES:
        raise ValueError("Escolhe uma distribuição válida.")
    return motor.completar(config)
#Resumindo: toda a função ler_config() serve para recolher,
#converter, validar e devolver os parâmetros necessários à simulação.

#A semente (seed) é um número que permite repetir uma sequência de números aleatórios.
def ler_semente(values):
    texto = values["-SEMENTE-"].strip() #le e remove os espaços no começo e no fim da string
    if texto == "": #verifica se o campo ta vazio 
        return None
    return int(texto) #converte para inteiro


def formatar(valor): #formata os resultados antes da interface gráfica
    if valor is None:
        return "--"
    if isinstance(valor, float): #verifica se a variável pertence a determinado tipos de dados.
        return f"{valor:.2f}" #limita a duas casas decimais
    return str(valor) 


def limpar(window): #limpa os resultados da simulação anterior antees de iniciar nova simulação.
    for i in range(NUM_CARTOES):
        window[f"-MOLDURA-{i}-"].update("Indicador") #altera o título do cartão
        window[f"-KPI-{i}-"].update("--") #substitui o resultado por "--", modifica um elemento da interface gráfica que foi criado
    window["-ANALISADORES-"].update("") #string vazia
    window["-TABELA_AMOSTRAS-"].update(values=[]) #remova todas as linhas com as amostras anteriores 
    for nome in GRAFICOS.values():
        window["-" + nome + "-"].update(visible=False)
#O .values() permite percorrer os valores do dicionário GRAFICOS.
#A condição visible=False faz com que cada gráfico deixe de estar visível na interface.

def mostrar_resultados(window, resultado):
    i = 0 #identifica o cartão onde cada resultado será apresentado
    for nome, valor in resultado["metricas"].items(): #O .items() permite percorrer simultaneamente as chaves e os valores de um dicionário.
        if i < NUM_CARTOES: #verifica se tem cartões disponíveis
            window[f"-MOLDURA-{i}-"].update(nome.replace("_", " ").capitalize())
            window[f"-KPI-{i}-"].update(formatar(valor))
            i = i + 1
#- .replace("_", " ") substitui os underscores por espaços.
#- .capitalize() coloca a primeira letra em maiúscula.
   
                                         
    maquinas = resultado["maquinas"]
    if isinstance(maquinas, dict): #verifica se é dicionário
        maquinas = maquinas.values() #.values ignora as chaves e acede somente aos valores do dicionario
    texto = "" #armazena as iinformações das máquinas para depois aparecerem na interface
    for maquina in maquinas:
        if isinstance(maquina, dict):
            for chave, valor in maquina.items():
                if valor is not None:
                    texto += chave + ": " + formatar(valor) + "   " #acrescentamos nome, 2 pontos, valor e espaço na string
        else:
            texto += formatar(maquina)
        texto += "\n" #mudança de linha
    window["-ANALISADORES-"].update(texto) #atualiza o campo dos analisadores contruidos 

    # Utiliza os dados reais do motor, nunca dados fictícios da aula.
    amostras = resultado.get("amostras", resultado.get("log_amostras", []))
    #procura a cjave "amostras", se nao existir porcura pela chave "log_amostras", se não procura por lista vazia
    if isinstance(amostras, dict):
        amostras = amostras.values() #verifica se são dicionários
    dados_tabela = []
    for a in amostras:
        dados_tabela.append([
            a.get("id", a.get("id_amostra", "--")),
            formatar(a.get("tempo_chegada")),
            formatar(a.get("tempo_inicio")),
            formatar(a.get("tempo_saida")),
            formatar(a.get("tempo_espera")),
            formatar(a.get("tempo_servico")),
            a.get("maquina", a.get("id_maquina", "--"))
        ]) #percorre as amostras
           #a. representa uma amostra em cada iteração
    window["-TABELA_AMOSTRAS-"].update(values=dados_tabela) #atualiza a tabela


def procurar_grafico(nome, inicio):
    # Procura o ficheiro PNG na pasta do programa e nas subpastas diretas.
    caminhos = glob.glob(nome) + glob.glob("*/" + nome)
#O módulo glob permite procurar ficheiros através dos seus nomes ou padrões.
#- glob.glob(nome) procura o ficheiro na pasta atual.
#- glob.glob("*/" + nome) procura o ficheiro nas subpastas diretas.
#- O + junta as duas listas de resultados.
    recente = None #inicia a variável mas ainda n sabemos qual é a mais recente
    for caminho in caminhos: #percorre todos os caminhos dos ficheiros encontrados
        if os.path.getmtime(caminho) >= inicio - 2:
#O os.path.getmtime() devolve o momento da última modificação de um ficheiro, em segundos desde uma referência temporal.
#O objetivo é evitar a utilização de gráficos antigos, pertencentes a simulações anteriores.
#O - 2 estabelece uma margem de tolerância de dois segundos.
            if recente is None or os.path.getmtime(caminho) > os.path.getmtime(recente):
#Existem duas possibilidades nesta condição:
#- recente is None: ainda não foi selecionado nenhum ficheiro.
#- os.path.getmtime(caminho) > os.path.getmtime(recente): o ficheiro atual foi modificado mais recentemente do que o ficheiro anteriormente selecionado.
#Se pelo menos uma destas condições for verdadeira, guardamos o caminho do ficheiro atual.
                recente = caminho
    return recente


def simular(window, values): #inicia e coordena a simulação 
    config = ler_config(values)
    semente = ler_semente(values)
    limpar(window)
    window["-STATUS-"].update("A simular...") #informa o utilizador que a simulação ja esta a decorrer
    window.refresh()
    inicio = time.time() #devolve um número com o momento atual

    # Chamada às funções dos outros elementos do grupo.
    resultado = motor.simular(config, semente) #executa a simulação
    estudo = analise.estudo_parametrico(config) #realiza o estudo parametrico
    analise.exportar(resultado) 
    graficos.desenhar(resultado, estudo)

    mostrar_resultados(window, resultado)
    faltam = [] #vai guardar o nome dos gráficos que n foram encontrados
    for nome in GRAFICOS.values():
        caminho = procurar_grafico(nome, inicio)
        if caminho is not None:
            window["-" + nome + "-"].update(filename=caminho, visible=True) #indica qual é o fichiuro da imagem e torna o gráfico visível.
            window["-COL-" + nome + "-"].contents_changed() #informa a coluna da interface que o conteúdo mudou
        else:
            faltam.append(nome)
    mensagem = "Simulação concluída."
    if faltam:
        mensagem += " Gráficos não encontrados: " + ", ".join(faltam) #junta os elementos que faltam em uma string
    if "amostras" not in resultado and "log_amostras" not in resultado: #verifica se existem registos das amostras
        mensagem += " O motor não devolveu o registo de amostras."
    window["-STATUS-"].update(mensagem)


def gravar_perfil(values): #guarda as configurações do utilizador em  um ficheiro JSON
    config = ler_config(values)
    config["semente"] = ler_semente(values)
    caminho = sg.popup_get_file("Gravar perfil", save_as=True,
                                default_extension=".json",
                                file_types=(("JSON", "*.json"),))
    if caminho:
        with open(caminho, "w", encoding="utf-8") as f:
            json.dump(config, f, indent=4, ensure_ascii=False)
        return "Perfil gravado."
    return "Gravação cancelada."


def carregar_perfil(window):
    caminho = sg.popup_get_file("Carregar perfil",
                                file_types=(("JSON", "*.json"),))
    if not caminho:
        return "Carregamento cancelado."
    with open(caminho, "r", encoding="utf-8") as f:
        perfil = json.load(f)
    if not isinstance(perfil, dict):
        raise ValueError("Perfil inválido.")

    config = dict(motor.PADRAO)
    config.update(perfil)
    if not isinstance(config["drain_queue"], bool):
        raise ValueError("Processar a fila deve ser verdadeiro ou falso.")
    # As chaves da janela são diferentes das chaves do dicionário do motor.
    semente = config.get("semente", 42)
    if semente is None:
        semente = ""
    novos_valores = {
        "-LAMBDA-": str(config["lambda_rate"]),
        "-MAQUINAS-": str(config["num_maquinas"]),
        "-DISTRIB-": config["service_distribution"],
        "-MEDIA_SERV-": str(config["mean_service_time"]),
        "-DESVIO-": str(config["service_std_dev"]),
        "-TEMPO_SIM-": str(config["simulation_time"]),
        "-DRAIN-": config["drain_queue"],
        "-SEMENTE-": str(semente)
    }
    ler_config(novos_valores)
    ler_semente(novos_valores)
    for chave in novos_valores:
        window[chave].update(novos_valores[chave])
    return "Perfil carregado."


def executar():
    window = criar_janela()
    stop = False

    # Ciclo de eventos, igual ao ensinado na aula.
    while not stop:
        event, values = window.read()
        if event in (sg.WINDOW_CLOSED, "-EXIT-"):
            stop = True
        else:
            try:
                if event == "-START-":
                    simular(window, values)
                elif event == "-LIMPAR-":
                    limpar(window)
                    window["-STATUS-"].update("Dados limpos.")
                elif event == "-GRAVAR-":
                    window["-STATUS-"].update(gravar_perfil(values))
                elif event == "-CARREGAR-":
                    window["-STATUS-"].update(carregar_perfil(window))
            except Exception as erro:
                window["-STATUS-"].update("Erro.")
                sg.popup_error(str(erro))

    window.close()

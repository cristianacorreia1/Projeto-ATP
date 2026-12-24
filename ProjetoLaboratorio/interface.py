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

    # Tabela de amostras, como no exemplo da secção 7.5 da aula.
    cabecalhos = ["ID", "Chegada (min)", "Início (min)", "Saída (min)",
                  "Espera (min)", "Duração (min)", "Analisador"]
    tabela = sg.Table(values=[], headings=cabecalhos,
                      key="-TABELA_AMOSTRAS-", num_rows=15,
                      auto_size_columns=False, col_widths=[9, 13, 12, 12, 13, 13, 11],
                      justification="center", display_row_numbers=False)

    separadores = [sg.Tab("Indicadores", indicadores),
                   sg.Tab("Amostras", [[tabela]])]
    for titulo in GRAFICOS:
        nome = GRAFICOS[titulo]
        # A coluna permite consultar imagens maiores através de barras de deslocamento.
        coluna = sg.Column([[sg.Image(key="-" + nome + "-", visible=False)]],
                           size=(740, 460), scrollable=True,
                           key="-COL-" + nome + "-")
        separadores.append(sg.Tab(titulo, [[coluna]]))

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
    config["lambda_rate"] = float(values["-LAMBDA-"].replace(",", "."))
    config["num_maquinas"] = int(values["-MAQUINAS-"])
    config["service_distribution"] = values["-DISTRIB-"]
    config["mean_service_time"] = float(values["-MEDIA_SERV-"].replace(",", "."))
    config["service_std_dev"] = float(values["-DESVIO-"].replace(",", "."))
    config["simulation_time"] = float(values["-TEMPO_SIM-"].replace(",", "."))
    config["drain_queue"] = values["-DRAIN-"]

    for chave in ["lambda_rate", "num_maquinas", "mean_service_time", "simulation_time"]:
        if not 0 < config[chave] < float("inf"):
            raise ValueError("Os valores de chegadas, máquinas, média e duração devem ser positivos.")
    if not 0 <= config["service_std_dev"] < float("inf"):
        raise ValueError("O desvio-padrão tem de ser maior ou igual a zero.")
    if config["service_distribution"] not in DISTRIBUICOES:
        raise ValueError("Escolhe uma distribuição válida.")
    return motor.completar(config)


def ler_semente(values):
    texto = values["-SEMENTE-"].strip()
    if texto == "":
        return None
    return int(texto)


def formatar(valor):
    if valor is None:
        return "--"
    if isinstance(valor, float):
        return f"{valor:.2f}"
    return str(valor)


def limpar(window):
    for i in range(NUM_CARTOES):
        window[f"-MOLDURA-{i}-"].update("Indicador")
        window[f"-KPI-{i}-"].update("--")
    window["-ANALISADORES-"].update("")
    window["-TABELA_AMOSTRAS-"].update(values=[])
    for nome in GRAFICOS.values():
        window["-" + nome + "-"].update(visible=False)


def mostrar_resultados(window, resultado):
    i = 0
    # Os nomes e os valores vêm do módulo do motor de simulação.
    for nome, valor in resultado["metricas"].items():
        if i < NUM_CARTOES:
            window[f"-MOLDURA-{i}-"].update(nome.replace("_", " ").capitalize())
            window[f"-KPI-{i}-"].update(formatar(valor))
            i += 1

    maquinas = resultado["maquinas"]
    if isinstance(maquinas, dict):
        maquinas = maquinas.values()
    texto = ""
    for maquina in maquinas:
        if isinstance(maquina, dict):
            for chave, valor in maquina.items():
                if valor is not None:
                    texto += chave + ": " + formatar(valor) + "   "
        else:
            texto += formatar(maquina)
        texto += "\n"
    window["-ANALISADORES-"].update(texto)

    # Utiliza os dados reais do motor, nunca dados fictícios da aula.
    amostras = resultado.get("amostras", resultado.get("log_amostras", []))
    if isinstance(amostras, dict):
        amostras = amostras.values()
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
        ])
    window["-TABELA_AMOSTRAS-"].update(values=dados_tabela)


def procurar_grafico(nome, inicio):
    # Procura o ficheiro PNG na pasta do programa e nas subpastas diretas.
    caminhos = glob.glob(nome) + glob.glob("*/" + nome)
    recente = None
    for caminho in caminhos:
        if os.path.getmtime(caminho) >= inicio - 2:
            if recente is None or os.path.getmtime(caminho) > os.path.getmtime(recente):
                recente = caminho
    return recente


def simular(window, values):
    config = ler_config(values)
    semente = ler_semente(values)
    limpar(window)
    window["-STATUS-"].update("A simular...")
    window.refresh()
    inicio = time.time()

    # Chamada às funções dos outros elementos do grupo.
    resultado = motor.simular(config, semente)
    estudo = analise.estudo_parametrico(config)
    analise.exportar(resultado)
    graficos.desenhar(resultado, estudo)

    mostrar_resultados(window, resultado)
    faltam = []
    for nome in GRAFICOS.values():
        caminho = procurar_grafico(nome, inicio)
        if caminho is not None:
            window["-" + nome + "-"].update(filename=caminho, visible=True)
            window["-COL-" + nome + "-"].contents_changed()
        else:
            faltam.append(nome)
    mensagem = "Simulação concluída."
    if faltam:
        mensagem += " Gráficos não encontrados: " + ", ".join(faltam)
    if "amostras" not in resultado and "log_amostras" not in resultado:
        mensagem += " O motor não devolveu o registo de amostras."
    window["-STATUS-"].update(mensagem)


def gravar_perfil(values):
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

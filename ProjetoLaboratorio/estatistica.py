import json

resultado_exemplo = {

    "config": {
        "num_maquinas": 2,
        "simulation_time": 60
    },

    "amostras": [
        {"id": "A1", "chegada": 0, "inicio": 0, "fim": 10},
        {"id": "A2", "chegada": 2, "inicio": 2, "fim": 12},
        {"id": "A3", "chegada": 5, "inicio": 10, "fim": 20},
        {"id": "A4", "chegada": 8, "inicio": 12, "fim": 22},
        {"id": "A5", "chegada": 15, "inicio": 20, "fim": 30}
    ],

    "maquinas": [
        {"id": "MQ_1", "tempo_total_trabalho": 30},
        {"id": "MQ_2", "tempo_total_trabalho": 25}
    ],

    "fila_historico": [
        {"tempo": 0, "tamanho": 0},
        {"tempo": 5, "tamanho": 1},
        {"tempo": 8, "tamanho": 2},
        {"tempo": 10, "tamanho": 1},
        {"tempo": 12, "tamanho": 0},
        {"tempo": 15, "tamanho": 1},
        {"tempo": 20, "tamanho": 0}
    ]
}


def calcular_metricas(resultado):

    # Obter os dados
    amostras = resultado["amostras"]
    maquinas = resultado["maquinas"]
    config = resultado["config"]

    tempo_simulado = config["simulation_time"]

    # 1. Volume de produção
    total_recebidas = len(amostras)

    amostras_concluidas = []

    for amostra in amostras:

        if amostra["fim"] is not None:
            amostras_concluidas.append(amostra)

    total_concluidas = len(amostras_concluidas)

    # 2. Tempos de espera
    tempos_espera = []

    for amostra in amostras:

        if amostra["inicio"] is not None:

            tempo_espera = amostra["inicio"] - amostra["chegada"]

            tempos_espera.append(tempo_espera)

    if len(tempos_espera) > 0:

        espera_media = sum(tempos_espera) / len(tempos_espera)

        espera_maxima = max(tempos_espera)

        sem_espera = 0

        for tempo in tempos_espera:

            if tempo == 0:
                sem_espera += 1

        percentagem_sem_espera = (
            sem_espera / len(tempos_espera)
        ) * 100

    else:
        espera_media = 0
        espera_maxima = 0
        percentagem_sem_espera = 0


    # 3. TURNAROUND TIME (tempo total que uma amostra permanece no laboratório)

    tempos_resposta = []

    for amostra in amostras_concluidas:
        tempo_resposta = amostra["fim"] - amostra["chegada"]
        tempos_resposta.append(tempo_resposta)

    if len(tempos_resposta) > 0:
        resposta_media = sum(tempos_resposta) / len(tempos_resposta)

    else:
        resposta_media = 0

    # 4. DIMENSÃO DA FILA

    # Obter o histórico da fila
    historico = resultado["fila_historico"]

    # Ordenar os acontecimentos pelo tempo
    historico = sorted(
        historico,
        key=lambda evento: evento["tempo"]
    )
#key=Significa: indica ao Python qual é a informação que deve utilizar para decidir a ordem.
#Por exemplo, cada elemento tem tempo e tamanho. 
#Nós queremos ordenar pelo tempo, não pelo tamanho.

    # Inicializar a área da fila
    area_fila = 0

    for i in range(len(historico)):
        tempo_atual = historico[i]["tempo"]
        tamanho_fila = historico[i]["tamanho"]

        # Determinar o próximo acontecimento
        if i < len(historico) - 1:
            proximo_tempo = historico[i + 1]["tempo"]

        else:
            proximo_tempo = tempo_simulado

        # Calcular a duração do intervalo
        duracao = proximo_tempo - tempo_atual

        # Calcular e acumular a área da fila
        area_fila += tamanho_fila * duracao

    # Calcular a dimensão média da fila
    if tempo_simulado > 0:

        fila_media = area_fila / tempo_simulado

    else:

        fila_media = 0

    # Calcular a dimensão máxima da fila
    if len(historico) > 0:
        fila_maxima = max(
            evento["tamanho"] for evento in historico
        )

    else:
        fila_maxima = 0
    # 5. TAXA DE OCUPAÇÃO DAS MÁQUINAS (percentagem do tempo em que cada máquina esteve efetivamente a trabalhar, em relação ao tempo total da simulação.)

    ocupacao_maquinas = []

    for maquina in maquinas:
        tempo_trabalho = maquina["tempo_total_trabalho"]

        if tempo_simulado > 0:
            ocupacao = (tempo_trabalho / tempo_simulado) * 100

        else:
            ocupacao = 0
        ocupacao_maquinas.append(ocupacao)

    # Calcular a ocupação global das máquinas
    numero_maquinas = len(maquinas)

    if numero_maquinas > 0 and tempo_simulado > 0:
        ocupacao_global = (
            sum(maquina["tempo_total_trabalho"] for maquina in maquinas)
            / (numero_maquinas * tempo_simulado)
        ) * 100

    else:
        ocupacao_global = 0


#6. DEVOLVER TODAS AS MÉTRICAS

    metricas = {

        "total_recebidas": total_recebidas,
        "total_concluidas": total_concluidas,

        "espera_media": espera_media,
        "espera_maxima": espera_maxima,
        "percentagem_sem_espera": percentagem_sem_espera,

        "resposta_media": resposta_media,

        "fila_media": fila_media,
        "fila_maxima": fila_maxima,

        "ocupacao_maquinas": ocupacao_maquinas,
        "ocupacao_global": ocupacao_global

    }

    return metricas

metricas = calcular_metricas(resultado_exemplo)
print(metricas)

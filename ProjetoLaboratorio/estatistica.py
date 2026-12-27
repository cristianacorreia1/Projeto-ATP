def calcular_metricas(resultado):

    metricas_motor = resultado["metricas"]

    ocupacao_maquinas = [
        maquina["taxa_ocupacao"]
        for maquina in resultado["maquinas"]
    ]

    tempos_espera = [
        amostra["tempo_espera"]
        for amostra in resultado["amostras"]
        if amostra["tempo_espera"] is not None
    ]

    resultados = {
        "total_recebidas": metricas_motor["total_recebidas"],
        "total_concluidas": metricas_motor["total_concluidas"],
        "espera_media": metricas_motor["espera_media"],
        "espera_maxima": metricas_motor["espera_maxima"],
        "percentagem_sem_espera": metricas_motor["percentagem_sem_espera"],
        "resposta_media": metricas_motor["resposta_media"],
        "fila_media": metricas_motor["fila_media"],
        "fila_maxima": metricas_motor["fila_maxima"],
        "ocupacao_maquinas": ocupacao_maquinas,
        "ocupacao_global": metricas_motor["ocupacao_global"],
        "tempos_espera": tempos_espera
    }

    return resultados

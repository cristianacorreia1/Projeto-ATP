import random
import math
EVENTO_CHEGADA = "CHEGADA"
EVENTO_SAIDA = "SAIDA"

def gera_intervalo_chegada(taxa_chegada_hora):
    taxa_minuto = taxa_chegada_hora / 60.0
    u = random.random()
    intervalo = -math.log(1 - u) / taxa_minuto
    return intervalo

def gera_tempo_servico(tipo_distrib, media, desvio=1.5):
    if tipo_distrib == "exponential":
        tempo = random.expovariate(1.0 / media)
    elif tipo_distrib == "uniform":
        tempo = random.uniform(max(1.0, media - 3.0), media + 3.0)
    elif tipo_distrib == "normal":
        tempo = random.gauss(media, desvio)
        if tempo < 1.0:
            tempo = 1.0
    else:
        tempo = media
    return tempo

def cria_maquinas(numero_maquinas):
    maquinas = []
    for i in range(numero_maquinas):
        maquina = {
            "id": f"MQ_{i + 1}",
            "ocupada": False,
            "amostra_atual": None,
            "inicio_ocupacao": 0.0,
            "tempo_total_trabalho": 0.0,
            "total_processadas": 0
        }
        maquinas.append(maquina)
    return maquinas

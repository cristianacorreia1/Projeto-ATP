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
    def simula_laboratorio(config):
    tempo_atual = 0.0
    contador_amostras = 0
    amostras_concluidas = 0
    lista_eventos = []
    fila_espera = []
    maquinas = cria_maquinas(config["num_maquinas"])
    contador_amostras = contador_amostras + 1
    t_primeira = gera_intervalo_chegada(config["lambda_rate"])
    if t_primeira <= config["simulation_time"]:
        lista_eventos.append(
            (t_primeira, EVENTO_CHEGADA, f"A_{contador_amostras}")
    )
    lista_eventos.append(
        (t_primeira, EVENTO_CHEGADA, f"A_{contador_amostras}")
    )
    while lista_eventos:
        lista_eventos.sort(key=lambda ev: ev[0])
        evento_atual = lista_eventos.pop(0)
        tempo_atual = evento_atual[0]
        tipo_evento = evento_atual[1]
        id_amostra = evento_atual[2]
        if tipo_evento == EVENTO_CHEGADA:
            prox_t = tempo_atual + gera_intervalo_chegada(config["lambda_rate"])
            if prox_t <= config["simulation_time"]:
                contador_amostras += 1
                lista_eventos.append((prox_t, EVENTO_CHEGADA, f"A_{contador_amostras}"))
            maquina_livre = next((m for m in maquinas if not m["ocupada"]), None)
            if maquina_livre:
                 maquina_livre["ocupada"] = True
                 maquina_livre["amostra_atual"] = id_amostra
                 maquina_livre["inicio_ocupacao"] = tempo_atual
                 duracao = gera_tempo_servico(config["service_distribution"],config["mean_service_time"])
                 lista_eventos.append((tempo_atual + duracao, EVENTO_SAIDA,id_amostra, maquina_livre["id"]))
            else:fila_espera.append({"id": id_amostra, "tempo_chegada": tempo_atual})
        elif tipo_evento == EVENTO_SAIDA:
             id_maquina = evento_atual[3]
             maq = next(m for m in maquinas if m["id"] == id_maquina)
             tempo_trabalho = tempo_atual - maq["inicio_ocupacao"]
             maq["tempo_total_trabalho"] += tempo_trabalho
             maq["total_processadas"] += 1
             amostras_concluidas += 1
             if fila_espera:
                 proxima = fila_espera.pop(0)
                 maq["amostra_atual"] = proxima["id"]
                 maq["inicio_ocupacao"] = tempo_atual
                 duracao = gera_tempo_servico(config["service_distribution"], config["mean_service_time"])
                 lista_eventos.append((tempo_atual + duracao, EVENTO_SAIDA, proxima["id"], maq["id"]))
            else:
                maq["ocupada"] = False
                maq["amostra_atual"] = None
    return {
        "amostras_concluidas": amostras_concluidas,
        "maquinas": maquinas,
        "tempo_final": tempo_atual
    }

"""Motor de simulação de eventos discretos de um laboratório de análises.

Unidade de tempo: minuto (a taxa de chegada é dada em amostras/hora).

Utilização pelos outros módulos:
    resultado = simular(config, semente)

O resultado é um dicionário com:
    config         parâmetros efetivamente usados
    semente        semente aleatória usada (ou None)
    metricas       indicadores globais
    maquinas       um dicionário por analisador
    amostras       um dicionário por amostra recebida
    fila_historico lista de {"tempo", "tamanho"} para o gráfico da fila
"""
import random
import math
EVENTO_CHEGADA = "CHEGADA"
EVENTO_SAIDA = "SAIDA"

DISTRIBUICOES = ["normal", "exponential", "uniform"]
TEMPO_MINIMO = 1.0  # duração mínima de uma análise (min)

PADRAO = {
    "lambda_rate": 20.0,               # amostras/hora
    "num_maquinas": 4,
    "service_distribution": "normal",
    "mean_service_time": 8.0,          # minutos
    "service_std_dev": 2.0,            # minutos
    "simulation_time": 480.0,          # minutos (8 h)
    "drain_queue": True
}

def completar(config):
    completa = dict(PADRAO)
    completa.update(config)

    for chave in ["lambda_rate", "mean_service_time", "simulation_time"]:
        if not 0 < completa[chave] < math.inf:
            raise ValueError(f"{chave} tem de ser um número positivo.")
    if not isinstance(completa["num_maquinas"], int) or completa["num_maquinas"] < 1:
        raise ValueError("num_maquinas tem de ser um inteiro positivo.")
    if not 0 <= completa["service_std_dev"] < math.inf:
        raise ValueError("service_std_dev não pode ser negativo.")
    if completa["service_distribution"] not in DISTRIBUICOES:
        raise ValueError("Distribuição de serviço desconhecida.")

    return completa




def gera_intervalo_chegada(taxa_chegada_hora):
    taxa_minuto = taxa_chegada_hora / 60.0
    u = random.random()
    intervalo = -math.log(1 - u) / taxa_minuto
    return intervalo

def gera_tempo_servico(tipo_distrib, media, desvio=2.0):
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


def insere_evento(eventos, evento):
    i = 0
    while i < len(eventos) and eventos[i][0] <= evento[0]:
        i += 1
    eventos.insert(i, evento)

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

def procura_maquina_livre(maquinas: list):
    return next((m for m in maquinas if not m["ocupada"]), None)

def cria_amostra(numero, tempo_chegada):
    return {
        "id": f"A_{numero}",
        "tempo_chegada": tempo_chegada,
        "tempo_inicio": None,
        "tempo_saida": None,
        "tempo_espera": None,
        "tempo_servico": None,
        "maquina": None
    }


def agenda_chegada(eventos, amostras, tempo_atual, config):
    tempo = tempo_atual + gera_intervalo_chegada(config["lambda_rate"])
    if tempo <= config["simulation_time"]:
        amostra = cria_amostra(len(amostras) + 1, tempo)
        amostras.append(amostra)
        insere_evento(eventos, (tempo, EVENTO_CHEGADA, amostra, None))


def inicia_analise(eventos, amostra, maquina,tempo_atual, config):
    duracao = gera_tempo_servico(config["service_distribution"], config["mean_service_time"],config["service_std_dev"])
    maquina["ocupada"] = True
    amostra["maquina"] = maquina["id"]
    amostra["tempo_inicio"] = tempo_atual
    amostra["tempo_espera"] = tempo_atual - amostra["tempo_chegada"]
    amostra["tempo_servico"] = duracao
    insere_evento(eventos, (tempo_atual + duracao, EVENTO_SAIDA, amostra, maquina))



def media(valores):
    return sum(valores) / len(valores) if valores else 0.0


def calcula_fila_media(historico, tempo_total):
    area = 0.0
    for i, registo in enumerate(historico):
        if i + 1 < len(historico):
            fim = historico[i + 1]["tempo"]
        else:
            fim = tempo_total
        area += registo["tamanho"] * (fim - registo["tempo"])
    return area / tempo_total


def calcula_metricas(amostras, maquinas, historico, tempo_total):
    esperas = [a["tempo_espera"] for a in amostras
               if a["tempo_espera"] is not None]
    respostas = [a["tempo_saida"] - a["tempo_chegada"] for a in amostras
                 if a["tempo_saida"] is not None]
    sem_espera = [e for e in esperas if e == 0]
    trabalho = sum(m["tempo_total_trabalho"] for m in maquinas)
    return {
        "total_recebidas": len(amostras),
        "total_concluidas": len(respostas),
        "amostras_por_processar": len(amostras) - len(respostas),
        "espera_media": media(esperas),
        "espera_maxima": max(esperas, default=0.0),
        "percentagem_sem_espera":
            100 * len(sem_espera) / len(esperas) if esperas else 0.0,
        "resposta_media": media(respostas),
        "fila_media": calcula_fila_media(historico, tempo_total),
        "fila_maxima": max(r["tamanho"] for r in historico),
        "ocupacao_global": 100 * trabalho / (len(maquinas) * tempo_total),
        "tempo_final": tempo_total
    }

def simular(config: dict, semente: int | None = None) -> dict:
    config = completar(config)
    if semente is not None:
        random.seed(semente)
    eventos = []
    fila_espera = []
    amostras = []
    maquinas = cria_maquinas(config["num_maquinas"])
    historico = [{"tempo": 0.0, "tamanho": 0}]
    tempo_atual = 0.0
    agenda_chegada(eventos, amostras, tempo_atual, config)
    while eventos:
        tempo_atual, tipo, amostra, maquina = eventos.pop(0)
        if tipo == EVENTO_CHEGADA:
            agenda_chegada(eventos, amostras, tempo_atual, config)
            livre = procura_maquina_livre(maquinas)
            if livre:
                inicia_analise(eventos, amostra, livre, tempo_atual, config)
            else:
                fila_espera.append(amostra)
        else:
            amostra["tempo_saida"] = tempo_atual
            maquina["tempo_total_trabalho"] += amostra["tempo_servico"]
            maquina["total_processadas"] += 1
            maquina["ocupada"] = False
            aberto = tempo_atual <= config["simulation_time"]
            if fila_espera and (aberto or config["drain_queue"]):
                inicia_analise(eventos, fila_espera.pop(0), maquina,
                               tempo_atual, config)
        if len(fila_espera) != historico[-1]["tamanho"]:
            historico.append({"tempo": tempo_atual,
                              "tamanho": len(fila_espera)})
    tempo_total = max(config["simulation_time"], tempo_atual)
    for m in maquinas:
        m["taxa_ocupacao"] = 100 * m["tempo_total_trabalho"] / tempo_total
    metricas = calcula_metricas(amostras, maquinas, historico, tempo_total)
    return {
        "config": config,
        "semente": semente,
        "metricas": metricas,
        "maquinas": maquinas,
        "amostras": amostras,
        "fila_historico": historico
    }
    
simula_laboratorio = simular
if __name__ == "__main__":
    for nome, valor in simular(PADRAO, 42)["metricas"].items():
        print(f"{nome}: {round(valor, 2)}")


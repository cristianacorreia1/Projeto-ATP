config = {
    "lambda_rate": 20.0,
    "num_maquinas": 4,
    "service_distribution": "normal",
    "mean_service_time": 8.0,
    "service_std_dev": 2.0,
    "simulation_time": 480,
    "drain_queue": True
}
maquinas ={
            "id": "MQ_1",
            "ocupada": False,
            "amostra_atual": None,
            "inicio_ocupacao": 0.0,
            "tempo_total_trabalho": 0.0,
            "total_processadas": 0
}
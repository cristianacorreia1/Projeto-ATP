from motor_simulacao import simula_laboratorio
config = {
    "lambda_rate": 20.0,
    "num_maquinas": 4,
    "service_distribution": "normal",
    "mean_service_time": 8.0,
    "service_std_dev": 2.0,
    "simulation_time": 480,
    "drain_queue": True
}
resultados = simula_laboratorio(config)
print(resultados)


"""Ponto de entrada do simulador de laboratório."""

import interface

if __name__ == "__main__":
    interface.executar()

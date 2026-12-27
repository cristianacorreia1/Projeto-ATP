import matplotlib.pyplot as plt # type: ignore #sempre que quisermos criar um gráfico, utilizamos plt
import numpy as np # type: ignore
import random

def gera_graficos_laboratorio(resultado, metricas, taxas_lambda=None, esperas_medias=None):
#os que têm None preciso do motor de simulação

    """
    Cria um painel com os quatro gráficos do laboratório.
    """

    fig, axs = plt.subplots(2, 2, figsize=(15, 10))


    # 1. EVOLUÇÃO DA FILA AO LONGO DO TEMPO
    #mostrar como varia o n de amostras que estao em fila de espera
    historico = resultado["fila_historico"]

    # Ordenar os acontecimentos pelo tempo
    historico = sorted(historico, key=lambda evento: evento["tempo"])

    #GRAFICO 1

    tempos_f = [p["tempo"] for p in historico]
    tamanhos_f = [p["tamanho"] for p in historico]

    #axs[0,0] escolhe o espaço do primeiro gráfico
    #step cria um gráfico em degraus
    #tempos_f eixo do X
    #tamanhos_f eixo do Y
    #post-queremos que o grafcio mude depois so tempo indicado
    #Escolhemos um gráfico em degraus porque a fila não está continuamente a aumentar ou diminuir: mantém-se com o mesmo tamanho até acontecer uma alteração.
    axs[0, 0].step(tempos_f, tamanhos_f, where="post", color="darkred", linewidth=1.5)
    axs[0, 0].axhline(metricas["fila_media"], color="black", linestyle="--", 
                          label=rf"Média $L_q$ = {metricas['fila_media']:.2f}")
    axs[0, 0].set_title("1. Evolução da Fila ao Longo do Tempo")
    axs[0, 0].set_xlabel("Tempo de Simulação (minutos)")
    axs[0, 0].set_ylabel("Número de amostras em espera")
    axs[0, 0].legend()
    axs[0, 0].grid(True, linestyle="--", alpha=0.5)
    #alpha controla a transparência da grelha

# 2. OCUPAÇÃO DAS MÁQUINAS
    ids_maq = [m["id"] for m in resultado["maquinas"]]
    ocup_maq = metricas["ocupacao_maquinas"]
        
    cores = ["#391111", "#762626", "#b63535", "#fd6161"][:len(ids_maq)]
# Criar o gráfico de barras
    barras = axs[0, 1].bar(ids_maq, ocup_maq, color=cores, edgecolor="black", width=0.5)

    axs[0, 1].axhline(metricas["ocupacao_global"],color="blue",linestyle="--",
                      label=rf"Média Global $\rho$ = {metricas['ocupacao_global']:.1f}%")
    #uma linha de referência para perceber se alguma máquina está a ser mais utilizada do que as restantes, comparando-a com a média do laboratório.
    axs[0, 1].set_ylim(0, 105) #limites do eixo y
    axs[0, 1].set_xlabel("Analisadores") #o stor nao pos, ns se pomos
    axs[0, 1].set_title("2. Ocupação das Máquinas (%)")
    axs[0, 1].set_ylabel("Utilização (%)") 
    for b in barras:
        axs[0, 1].text(b.get_x() + b.get_width()/2,b.get_height() + 2,
        f"{b.get_height():.1f}%",ha='center',fontweight='bold')
        #axs[0, 1].text() - serve para escrever texto no grafico
        #b.get_x() + b.get_width()/2 - determina a posição horizontal do texto
        #b.get_height() + 2 - determina a posição vertical do texto
        #f"{b.get_height():.1f}%" - o texto que aparece, acrescenta a percentagem
        #ha='center' → centra o texto horizontalmente.
        #tweight='bold' → coloca o texto a negrito.
    axs[0, 1].legend()
    axs[0, 1].grid(True, axis="y", linestyle="--", alpha=0.5)
    #metem uma grelha com linhas horizontais

# 3. Histograma dos Tempos de Espera - em vez de mostrar a evolução ao longo do tempo ou comparar máquinas, vai mostrar quanto tempo as amostras ficam à espera e quantas amostras tiveram cada tempo de espera
    axs[1, 0].hist(metricas["tempos_espera"], bins=15, color="teal", edgecolor="black", alpha=0.7)
    axs[1, 0].axvline(metricas["espera_media"], color="red", linestyle="--", 
                      label=rf"Média $W_q$ = {metricas['espera_media']:.2f} min")
    axs[1, 0].set_title("3. Histograma dos Tempos de Espera")
    axs[1, 0].set_xlabel("Tempo de Espera (minutos)")
    axs[1, 0].set_ylabel("Número de Amostras")
    axs[1, 0].legend()
    axs[1, 0].grid(True, linestyle="--", alpha=0.5)

    # 4. Estudo Paramétrico de Gargalos (Bottlenecks): Variação de lambda de 10 a 60
    # aumento do tempo medio de espera com o aumento da chegada de amostras
    taxas_lambda = list(range(10, 61, 5))
    #testar desde 10 até 60 amostras por hora, aumentando de 5 em 5
    esperas_medias = []
    resultados_cenarios = []
    
    for taxa in taxas_lambda:
        cfg_teste = dict(PADRAO)
        #cfg teste - cópia da configuração original que utilizamos para fazer experiências
        cfg_teste["lambda_rate"] = taxa
        medias_rep = [] #guarda as médias de espera das várias repetições para uma única taxa de chegada.
        ocupacoes_rep = []
        filas_rep = []    
        
        for s in [10, 20, 30]: #sementes aleatórias (seeds) que usamos para fazer simulações diferentes
            r = simular(cfg_teste, semente=s)
            metricas_teste = calcular_metricas(r)
            medias_rep.append(metricas_teste["espera_media"])
            ocupacoes_rep.append(metricas_teste["ocupacao_global"])
            filas_rep.append(metricas_teste["fila_media"])
        espera_media = np.mean(medias_rep)
        ocupacao_media = np.mean(ocupacoes_rep)
        fila_media = np.mean(filas_rep)

        esperas_medias.append(espera_media)
        resultados_cenarios.append({
        "taxa_chegada": taxa,
        "espera_media": espera_media,
        "ocupacao_global": ocupacao_media,
        "fila_media": fila_media
    })

    print("\n===== ESTUDO DE GARGALOS =====")

    for cenario in resultados_cenarios:
        print(f"\nTaxa de chegada: {cenario['taxa_chegada']} amostras/hora")
        print(f"Espera média: {cenario['espera_media']:.2f} min")
        print(f"Ocupação global: {cenario['ocupacao_global']:.2f}%")
        print(f"Fila média: {cenario['fila_media']:.2f}")

    axs[1, 1].plot(taxas_lambda, esperas_medias, marker="o", color="darkorange", linewidth=2)
    #plot - grafico de linhas; o - cada ponto um o
    
    # Capacidade máxima teórica de serviço: c * (60 / mu) = 4 * (60 / 8) = 30 amostras/hora
    cap_maxima = PADRAO["num_maquinas"] * (60.0 / PADRAO["mean_service_time"])
    axs[1, 1].axvline(cap_maxima, color="red", linestyle=":", label=f"Capacidade Máxima ({cap_maxima:.0f} am/h)")
    axs[1, 1].set_title(r"4. Estudo Paramétrico de Gargalo ($\lambda$ vs $W_q$)")
    #r serve para manter as / e nao interpretar como caracter especial
    axs[1, 1].set_xlabel(r"Taxa de Chegada $\lambda$ (amostras/hora)")
    axs[1, 1].set_ylabel(r"Tempo Médio de Espera $W_q$ (min)")
    axs[1, 1].legend()
    axs[1, 1].grid(True, linestyle="--", alpha=0.5)
    
    plt.tight_layout() #organiza os graficos
    plt.show() #apresenta os graficos no ecra

# Desenhar o painel analítico
if __name__ == "__main__":

    resultado = simular(PADRAO, semente=42)

    metricas = calcular_metricas(resultado)

    gera_graficos_laboratorio(resultado, metricas)

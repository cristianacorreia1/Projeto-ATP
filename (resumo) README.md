# Projeto-ATP

# 1. configuracao.json
Guarda os parâmetros de configuração do laboratório, possivelmente:
- Número de analisadores.
- Taxa de chegada das amostras.
- Tempo médio de análise.
- Desvio-padrão.
- Duração da simulação.
Não é um ficheiro de código Python, mas sim um ficheiro de dados.

# 2. estatistica.py
Responsável pela análise estatística dos resultados da simulação.

Pode calcular, por exemplo:
- Tempo médio de espera.
- Taxa de ocupação.
- Produtividade.
- Estudo paramétrico.
- Identificação de gargalos.

# 3. graficos.py
Responsável pela criação dos gráficos que serão apresentados na interface:
- Fila.
- Ocupação.
- Esperas.
- Gargalos.

# 4. interface.py 
Responsável por toda a interação com o utilizador:
- Construção da janela.
- Campos de configuração.
- Botões e separadores.
- Validação dos dados.
- Apresentação dos indicadores.
- Apresentação das tabelas e dos gráficos.
- Gravação e carregamento de perfis.
- Gestão dos eventos.
São as 299 linhas que estudámos.

# 5. main.py
É o ponto de entrada do programa. Chama a interface gráfica para iniciar a aplicação.
6. motor_simulacao.py
É o coração do projeto. Simula o funcionamento do laboratório:
- Chegada das amostras.
- Formação das filas.
- Disponibilidade dos analisadores.
- Processamento das amostras.
- Tempos de espera e de serviço.

# 6. motor_simulacao.py
É o coração do projeto. Simula o funcionamento do laboratório:
- Chegada das amostras.
- Formação das filas.
- Disponibilidade dos analisadores.
- Processamento das amostras.
- Tempos de espera e de serviço.

# 7. requirements.txt
Contém a lista de bibliotecas externas que precisam de ser instaladas para executar o projeto.
8. README.md
É o manual do projeto. Normalmente contém a descrição, os objetivos, as instruções de instalação e de utilização.

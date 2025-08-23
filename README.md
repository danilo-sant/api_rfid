Documentação Técnica do Projeto: Sistema de Coleta de Dados RFID com Infraestrutura em Nuvem
Data de Criação: 23 de Agosto de 2025

Autor: Danilo Santos


# 1. Resumo do Projeto
Este projeto consiste no desenvolvimento de um sistema completo de Internet das Coisas (IoT) para a coleta de dados de tags RFID. A solução é composta por um dispositivo de hardware (ESP32 com uma antena da Viaonda utilizando o protocolo Wiegand) que captura os identificadores das tags e os transmite para uma infraestrutura de back-end totalmente baseada em nuvem. O back-end, por sua vez, é responsável por receber, processar e armazenar esses dados de forma segura e escalável, tornando-os disponíveis para futuras consultas e análises. O objetivo foi criar uma solução robusta, profissional e desacoplada do ambiente de desenvolvimento local.

# 2. Arquitetura da Solução
O sistema foi projetado com uma arquitetura de microsserviços distribuída, garantindo que cada componente tenha uma responsabilidade única e possa ser gerenciado de forma independente. O fluxo de dados ponta a ponta é o seguinte:

Dispositivo IoT (Hardware) -> Rede Wi-Fi -> API (Aplicação na Nuvem) -> Banco de Dados (Nuvem)

    2.1 Dispositivo IoT (ESP32): O hardware, posicionado fisicamente no local de leitura, captura o código da tag RFID através de uma antena da Viaonda utilizando o protocolo Wiegand.

    2.2 Rede Wi-Fi: O ESP32 utiliza a rede Wi-Fi local para se conectar à internet.

    2.3 API (Aplicação na Nuvem): Um serviço de back-end público, hospedado na internet, que serve como porta de entrada para os dados. Sua única função é receber os dados do ESP32, validá-los e enviá-los para o banco de dados.

    2.4 Banco de Dados (Nuvem): Um banco de dados PostgreSQL gerenciado, que armazena de forma segura e persistente todas as leituras de RFID recebidas pela API.

# 3. Componentes e Tecnologias Utilizadas
A implementação do projeto envolveu uma variedade de ferramentas, linguagens e serviços de software e hardware.
    3.1. Hardware
        * Microcontrolador: ESP32 DEVKIT V1, escolhido por sua conectividade Wi-Fi nativa, bom poder de processamento e baixo custo.
        * Leitor RFID: Antena da marca Viaonda com comunicação via protocolo Wiegand (pinos D0 e D1).
        * Componentes Adicionais: Placa de circuito com LEDs de status (verde para sucesso, vermelho para erro).

    3.2. Linguagens de Programação
        * C++ (com Framework Arduino): Utilizada para a programação do firmware do ESP32. Responsável pela lógica de leitura do sensor, conexão Wi-Fi e comunicação com a API.
        * Python 3: Utilizada para o desenvolvimento da API de back-end, escolhida pela sua simplicidade, ecossistema robusto e pelo framework FastAPI.

    3.3. Software e Ferramentas de Desenvolvimento
        * Visual Studio Code (VS Code): Editor de código principal, utilizado tanto para o desenvolvimento do firmware (com a extensão PlatformIO) quanto para a API em Python.
        * Arduino IDE: Alternativa para a programação do ESP32, utilizada para a validação do código .ino.
        * Git e GitHub: Sistema de controle de versão para o código da API, essencial para o deploy automatizado.
        * PowerShell / Terminal: Interface de linha de comando para gerenciamento de ambientes virtuais Python, pacotes e comandos Git.

    3.4. Infraestrutura em Nuvem
        * Render (PaaS - Plataforma como Serviço):
        * Função: Hospedagem da API em Python/FastAPI.
        * Detalhes: A Render foi conectada ao repositório do GitHub para realizar o deploy contínuo e automatizado. Ela gerencia o servidor, a execução do código, a exposição da API a uma URL pública e a configuração de variáveis de ambiente seguras.
        * Supabase (DBaaS - Banco de Dados como Serviço):
        * Função: Hospedagem do banco de dados PostgreSQL.
        * Detalhes: O Supabase proveu uma instância PostgreSQL gerenciada, segura e escalável. Foi utilizado para criar a tabela leituras_rfid e nos forneceu a URL de conexão direta utilizada pela API para armazenar os dados.

    3.5. Bibliotecas e Frameworks Chave
    * Para a API (Python):
        * FastAPI: Framework web de alta performance para a construção da API.
        * Uvicorn: Servidor ASGI utilizado para rodar a API em ambiente de desenvolvimento.
        * Gunicorn: Servidor de produção WSGI, utilizado na Render para gerenciar os processos do Uvicorn, garantindo robustez.
        * Psycopg2: Adaptador (driver) que permite a comunicação entre o Python e o banco de dados PostgreSQL.
        * Python-dotenv: Utilizada para carregar variáveis de ambiente de um arquivo .env durante o desenvolvimento local.
    * Para o ESP32 (C++):
        * Wiegand-ESP32: Biblioteca para decodificar o protocolo Wiegand a partir dos pinos GPIO, utilizando interrupções para não bloquear o processador.
        * ArduinoJson: Utilizada para criar o corpo (body) da requisição HTTP no formato JSON.
        * WiFi.h e HTTPClient.h: Bibliotecas nativas do ESP32 para conectividade Wi-Fi e para realizar requisições HTTP POST para a API.

# 4. Detalhamento do Funcionamento e Fluxo de Dados
O processo completo, desde a leitura de uma tag até o seu armazenamento, ocorre da seguinte forma:
    1. Captura no ESP32:
       * O ESP32 está em um loop contínuo, mas a leitura do Wiegand é baseada em interrupções. Quando uma tag é aproximada, os pinos D0 e D1 da antena geram pulsos.
       * A biblioteca Wiegand-ESP32 captura esses pulsos em background e, ao decodificar um código completo, aciona uma função de callback (wiegandReceived).
       * Essa função sinaliza para o loop principal que um novo código foi lido.
    2. Processamento e Envio (ESP32):

        * O código da tag, recebido como um número decimal, é convertido para uma String no formato hexadecimal (ex: 72C50000).
        * Usando a ArduinoJson, o ESP32 monta um payload JSON, como: {"rfid_tag": "72C50000", "leitor_id": "VIAONDA_ENTRADA_PRINCIPAL"}.
        * O ESP32 então inicia uma conexão HTTP com o servidor da Render, usando a URL pública da API.
        * Ele envia uma requisição do tipo HTTP POST para o endpoint /leitura, com o payload JSON no corpo da requisição.
        * Os LEDs na placa fornecem feedback visual: verde pisca se a requisição for bem-sucedida (código 200), vermelho pisca se houver falha.
    3. Recebimento e Validação (API na Render):

        * A API FastAPI, rodando na Render, recebe a requisição no endpoint @app.post("/leitura").
        * O framework automaticamente valida se o JSON recebido corresponde à estrutura esperada (definida pela classe LeituraRFID com Pydantic).
        * A API lê a URL de conexão com o banco de dados a partir das variáveis de ambiente configuradas na Render, garantindo que as credenciais não fiquem expostas no código.
    4. Armazenamento (API -> Supabase):

        * Usando a biblioteca psycopg2, a API estabelece uma conexão segura com o banco de dados PostgreSQL no Supabase.
        * Ela executa um comando INSERT INTO leituras_rfid (rfid_tag, leitor_id) VALUES (%s, %s), passando os dados recebidos.
        * O banco de dados armazena a nova linha. A coluna data_hora_leitura é preenchida automaticamente com o timestamp atual, graças à configuração DEFAULT now().
        * A API então envia uma resposta de sucesso (JSON com status 200) de volta para o ESP32.
Este ciclo completo, do mundo físico à nuvem, ocorre em poucos segundos, criando um registro confiável e em tempo real de cada leitura de tag.
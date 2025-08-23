# Guia Completo: Deploy de API Python (FastAPI) com Banco de Dados PostgreSQL na Nuvem Usando Render e Supabase
Este tutorial detalha o processo completo para publicar uma aplicação de back-end, levando-a de um ambiente de desenvolvimento local para uma infraestrutura de nuvem profissional, escalável e com um custo inicial zero.

## Tecnologias Escolhidas:
    * Hospedagem da API (PaaS): Render - Pela sua simplicidade, integração com o GitHub e um generoso plano gratuito.
    * Banco de Dados (DBaaS): Supabase - Por oferecer uma instância PostgreSQL robusta, também com um excelente plano gratuito e uma interface de usuário intuitiva.

## Pré-requisitos:
    * Uma API em Python pronta para ser publicada (neste guia, usamos FastAPI como exemplo).
    * Uma conta no GitHub (<github.com>).
    * Git instalado no seu computador (<git-scm.com>).

## Parte 1: Configurando o Banco de Dados PostgreSQL com Supabase
Nesta fase, criaremos nosso banco de dados na nuvem.

    1.1 Criação da Conta e do Projeto
        1.1.1 Acesse <supabase.com> e crie uma nova conta. Recomenda-se usar a opção "Continue with GitHub" para facilitar integrações futuras.
        1.1.2 Após o login, no seu painel (Dashboard), clique em "New Project".
        1.1.3 Escolha uma organização (pode ser seu nome de usuário).
        1.1.4 Preencha os detalhes do projeto:
            * Name: Um nome para seu projeto (ex: meu-projeto-api).
            * Database Password: Crie uma senha forte. É CRUCIAL que você anote esta senha em um local seguro. Você precisará dela em breve.
            * Region: Escolha a região geograficamente mais próxima de você para menor latência (ex: Brazil (São Paulo)).
        1.1.5 Clique em "Create new project". Aguarde alguns minutos enquanto o Supabase prepara sua infraestrutura.
    1.2 Criando a Tabela de Dados
        1.2.1 Com o projeto criado, acesse o painel. No menu esquerdo, clique no ícone de tabela (Table Editor).
        1.2.2 Clique em "Create a new table".
        1.2.3 Configure sua tabela. Por exemplo, para uma tabela que armazena leituras de RFID:
            * Name: leituras_rfid
            * Description: (Opcional) "Tabela para armazenar dados de leituras de tags RFID".
            * Enable Row Level Security (RLS): Desmarque esta opção por enquanto para simplificar o acesso da API.
        1.2.4 Defina as colunas:
            * id: Já vem por padrão. Mantenha como int8, is Primary Key e is Identity.
            * rfid_tag: Mude o tipo para varchar ou text.
            * leitor_id: Mude o tipo para varchar ou text.
            * data_hora_leitura: Mantenha o tipo timestamptz e, no campo Default Value, selecione a opção now(). Isso fará com que o banco de dados insira a data e hora automaticamente.
        1.2.5 Clique em "Save".
    1.3 Obtendo a URL de Conexão (O Passo Crucial)
    Esta é a "chave" que sua API usará para se conectar ao banco. É aqui que resolvemos um problema comum de compatibilidade de rede com a Render.
        1.3.1 No painel superior do seu projeto Supabase, clique em "Connect".
        1.3.2 Uma janela pop-up aparecerá. IGNORE a primeira seção ("Direct connection").
        1.3.3 Role para baixo dentro desta janela até encontrar a seção "Transaction pooler".
        1.3.4 Você verá uma URL de conexão no formato: postgresql://postgres:[YOUR-PASSWORD]@aws-0-sa-east-1.pooler.supabase.com:6543/postgres
        1.3.5 Copie esta URL. Ela é a correta para usar com a Render, pois garante compatibilidade de rede (IPv4).
        1.3.6 *Lembre de alterar o campo [YOUR-PASSWORD] e inserir a senha que você criou do banco de dados*

## Parte 2: Preparando a API Python para o Deploy
Antes de enviar seu código para a Render, precisamos prepará-lo para um ambiente de produção.

    2.1 Gerenciar Dependências com requirements.txt
        2.1.1 No terminal do seu projeto, com o ambiente virtual ativo, instale o Gunicorn, um servidor de produção robusto: pip install gunicorn
        2.1.2 Gere (ou atualize) seu arquivo requirements.txt no terminal do seu projeto, com o ambiente virtual ativo. Este arquivo informa à Render todas as bibliotecas que seu projeto necessita: pip freeze > requirements.txt
    2.2 Usar Variáveis de Ambiente para as Credenciais
    Nunca coloque senhas ou chaves diretamente no código. Vamos modificá-lo para ler a URL do banco de dados de forma segura.
        * No seu arquivo main.py, substitua a parte da conexão por:
            ~~~python
            import os

            # Esta linha lê a variável de ambiente configurada na Render
            DATABASE_URL = os.getenv("DATABASE_URL")

            # ...

            def get_db_connection():
                # ...
                conn = psycopg2.connect(DATABASE_URL)
                return conn
            ~~~
    2.3 Enviar o Código para o GitHub
    Certifique-se de que todas as suas alterações, incluindo o requirements.txt atualizado e o main.py modificado, foram enviadas para o seu repositório no GitHub.

## Parte 3: Fazendo o Deploy da API com Render
Agora vamos colocar a API no ar.

    3.1 Criação da Conta e do Serviço
        3.1.1 Acesse <render.com> e crie uma conta, conectando-a ao seu GitHub.
        3.1.2 No painel, clique em "New +" > "Web Service".
        3.1.3 Selecione o repositório do GitHub onde está sua API e clique em "Connect".
    3.2 Configurações do Serviço de API
    Preencha os campos da seguinte forma:
        * Name: Um nome único para seu serviço (ex: minha-api-rfid). Este nome fará parte da URL pública.
        * Region: Escolha a região mais próxima.
        * Branch: main (ou a branch principal do seu projeto).
        * Build Command: pip install -r requirements.txt.
        * Start Command: gunicorn -w 4 -k uvicorn.workers.UvicornWorker main:app.
          * Detalhes do comando:
            * gunicorn: Inicia o servidor de produção.
            * -w 4: Cria 4 "workers" (processos) para lidar com requisições, aumentando a capacidade.
            * -k uvicorn.workers.UvicornWorker: Diz ao Gunicorn para usar o Uvicorn, que é compatível com o FastAPI (ASGI).
            * main:app: Informa para rodar o objeto app que está dentro do arquivo main.py.
        * Instance Type: Selecione o plano "Free".
    3.3 Configurando a Variável de Ambiente
        3.3.1 Antes de finalizar, role para baixo até a seção "Environment".
        3.3.2 Clique em "Add Environment Variable".
            * Key: DATABASE_URL
            * Value: Cole aqui a URL do "Transaction pooler" que você copiou do Supabase. Lembre-se de substituir [YOUR-PASSWORD] pela sua senha real, sem os colchetes.
    3.4 Deploy e Verificação
        3.4.1 Clique em "Create Web Service".
        3.4.2 A Render iniciará o processo de deploy. Você pode acompanhar o progresso na aba "Logs".
        3.4.3 Aguarde até que o log exiba a mensagem "Your service is live".
        3.4.4 Sua API estará disponível na URL pública fornecida no topo da página. Você pode testá-la acessando a URL base (ex: https://minha-api-rfid.onrender.com) ou a documentação interativa em .../docs.
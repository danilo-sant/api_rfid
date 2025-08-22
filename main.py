import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import psycopg2
from dotenv import load_dotenv

# Carrega as variáveis de ambiente do arquivo .env (apenas para desenvolvimento local)
load_dotenv()

# --- Configurações do Banco de Dados (agora lidas de forma segura) ---
DATABASE_URL = os.getenv("DATABASE_URL")

# Cria a aplicação FastAPI
app = FastAPI()

# Define a estrutura de dados que a API vai esperar receber
class LeituraRFID(BaseModel):
    rfid_tag: str
    leitor_id: str

# Função para conectar ao banco de dados
def get_db_connection():
    try:
        # Usa a URL de conexão obtida do ambiente
        conn = psycopg2.connect(DATABASE_URL)
        return conn
    except psycopg2.OperationalError as e:
        print(f"### ERRO DE CONEXÃO COM O BANCO: {e} ###")
        raise HTTPException(status_code=500, detail=f"Erro ao conectar ao banco de dados: {e}")

# Endpoint para registrar uma nova leitura
@app.post("/leitura")
def registrar_leitura(leitura: LeituraRFID):
    conn = None
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        query = "INSERT INTO leituras_rfid (rfid_tag, leitor_id) VALUES (%s, %s)"
        cur.execute(query, (leitura.rfid_tag, leitura.leitor_id))
        
        conn.commit()
        cur.close()
        
        return {"status": "sucesso", "mensagem": "Leitura da tag registrada na nuvem!"}
    
    except Exception as e:
        print(f"### OCORREU UM ERRO GRAVE: {e} ###")
        if conn:
            conn.rollback()
        raise HTTPException(status_code=500, detail=f"Erro interno no servidor: {e}")
    finally:
        if conn:
            conn.close()

# Endpoint inicial para verificar se a API está funcionando
@app.get("/")
def health_check():
    return {"status": "API de RFID está online na nuvem!"}
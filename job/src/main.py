import os
import requests
from sqlalchemy import create_engine, text


URL = "https://randomuser.me/api/?results=5"


engine = create_engine(os.getenv("POSTGRES_URL"))
con = engine.connect()


con.execute(text("""
CREATE TABLE IF NOT EXISTS random_users (
    nome VARCHAR(100),
    sobrenome VARCHAR(100),
    email VARCHAR(150),
    genero VARCHAR(20),
    idade INT,
    telefone VARCHAR(50),
    pais VARCHAR(100),
    cidade VARCHAR(100),
    estado VARCHAR(100),
    rua VARCHAR(150),
    numero INT,
    foto TEXT
)
"""))

con.commit()



def extract_users():

    response = requests.get(URL)

    if response.status_code != 200:
        raise Exception(f"Erro API: {response.status_code}")

    data = response.json()

    users = []

    for user in data["results"]:

        users.append({
            "nome": user["name"]["first"],
            "sobrenome": user["name"]["last"],
            "email": user["email"],
            "genero": user["gender"],
            "idade": user["dob"]["age"],
            "telefone": user["phone"],
            "pais": user["location"]["country"],
            "cidade": user["location"]["city"],
            "estado": user["location"]["state"],
            "rua": user["location"]["street"]["name"],
            "numero": user["location"]["street"]["number"],
            "foto": user["picture"]["large"]
        })

    return users



def load_users(users):

    query = text("""
        INSERT INTO random_users (
            nome, sobrenome, email, genero,
            idade, telefone, pais, cidade,
            estado, rua, numero, foto
        )
        VALUES (
            :nome, :sobrenome, :email, :genero,
            :idade, :telefone, :pais, :cidade,
            :estado, :rua, :numero, :foto
        )
    """)

    for user in users:
        con.execute(query, user)

    con.commit()



# execução automática do container

users = extract_users()

load_users(users)

print("ETL executado com sucesso!")
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage
import base64
import json

prompt_template = """
Na imagem existem vários crachás.

Extraia todos os crachás encontrados.

Retorne APENAS um JSON válido no formato:

[
    {
        "nome": "",
        "turma": ""
    }
]

Não escreva explicações.
Não use markdown.
Não use ```json.

As turmas sao:
AUX.Logistica,
AUX.Administrativo,
Auxiliar de Elétrica e Refrigeração
"""

caminho_img = "fotos/imagem_2.jpeg"
def ler_imagem(caminho_img):
    with open(caminho_img, "rb") as foto:
        return base64.b64encode(foto.read()).decode("utf-8")

model = ChatOllama(
        model = "gemma4",
    )

def ler_cracha(imagem):

    mensagem = HumanMessage(
        content=[
            {"type": "text", "text": prompt_template},
            {
                "type": "image_url",
                "image_url": f"data:image/jpeg;base64,{imagem}"
            }
        ]
    )
    resposta = model.invoke([mensagem])
    return json.loads(resposta.content.strip())


lista_faltas = []

def guardar_falta(dados):
    for aluno in dados:
        lista_faltas.append({
            "nome": aluno.get("nome", ""),
            "turma": aluno.get("turma", "")
        })


def ler_crachas():
    foto_falta = ler_imagem(caminho_img)
    dados = ler_cracha(foto_falta)
    guardar_falta(dados)
    return lista_faltas

tudo = ler_crachas()
print (tudo)


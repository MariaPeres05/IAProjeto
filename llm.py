# =============================================================
#  MÓDULO LLM LOCAL — Atrações por Cidade
#  Trabalho Prático Final — Métodos de Procura, OCR e LLM
# =============================================================
#
#  Este ficheiro:
#   1. Liga-se ao Ollama (LLM a correr localmente)
#   2. Envia o nome de uma cidade portuguesa
#   3. Recebe as 3 principais atrações turísticas
#   4. Mostra o resultado formatado no ecrã
#
#  INSTALAÇÃO:
#   1. Vai a https://ollama.com e instala o Ollama
#   2. Abre o terminal e corre: ollama pull llama3.2
#   3. O Ollama fica a correr em segundo plano automaticamente
#
#  NOTA: O modelo llama3.2 ocupa ~2GB de espaço em disco.
#        Só precisas de descarregar uma vez.
# =============================================================

import requests
import json


# ------------------------------------------------------------------
# CONFIGURAÇÃO
# ------------------------------------------------------------------

OLLAMA_URL    = "http://localhost:11434/api/generate"
MODELO        = "llama3.2"   # podes mudar para "mistral" ou outro


# ------------------------------------------------------------------
# FUNÇÃO PRINCIPAL
# ------------------------------------------------------------------

def obter_atracoes(cidade):
    """
    Pergunta ao LLM local quais são as 3 principais atrações de uma cidade.

    Parâmetros:
        cidade (str): nome da cidade portuguesa
                      Ex: "Lisboa", "Porto", "Évora"

    Devolve:
        str: resposta do LLM com as 3 atrações
             ou None se o Ollama não estiver disponível
    """

    print(f"\n{'='*50}")
    print(f"  ATRAÇÕES DE {cidade.upper()}")
    print(f"{'='*50}")

    # Verifica se o Ollama está a correr
    if not ollama_disponivel():
        print("AVISO: Ollama não está a correr.")
        print("Inicia o Ollama e tenta novamente.")
        print("A usar resposta de demonstração...")
        return resposta_demo(cidade)

    # Constrói o prompt — instruções claras para o LLM
    prompt = f"""És um guia turístico especializado em Portugal.
Lista as 3 principais atrações turísticas de {cidade}, Portugal.
Para cada atração, dá uma descrição curta de 1 frase.
Responde em português, de forma direta e concisa.
Formato:
1. [Nome da atração]: [descrição curta]
2. [Nome da atração]: [descrição curta]
3. [Nome da atração]: [descrição curta]"""

    print(f"A consultar LLM local ({MODELO})...")

    try:
        # Envia o pedido ao Ollama
        resposta = requests.post(
            OLLAMA_URL,
            json={
                "model":  MODELO,
                "prompt": prompt,
                "stream": False       # recebe tudo de uma vez
            },
            timeout=60                # espera até 60 segundos
        )

        # Verifica se correu bem
        resposta.raise_for_status()

        # Extrai o texto da resposta
        dados = resposta.json()
        texto = dados.get("response", "").strip()

        if texto:
            print(f"\nResposta do LLM:\n")
            print(texto)
            return texto
        else:
            print("O LLM devolveu uma resposta vazia.")
            return None

    except requests.exceptions.ConnectionError:
        print("ERRO: Não foi possível ligar ao Ollama.")
        print("Certifica-te que o Ollama está instalado e a correr.")
        print("A usar resposta de demonstração...")
        return resposta_demo(cidade)

    except requests.exceptions.Timeout:
        print("ERRO: O LLM demorou demasiado a responder (>60s).")
        print("Tenta novamente ou usa um modelo mais pequeno.")
        return None

    except Exception as e:
        print(f"ERRO inesperado: {e}")
        return None


def obter_atracoes_cidades(lista_cidades):
    """
    Obtém atrações para uma lista de cidades (ex: o caminho encontrado).

    Parâmetros:
        lista_cidades (list): lista de nomes de cidades
                              Ex: ["Braga", "Porto", "Faro"]

    Devolve:
        dict: dicionário {cidade: texto_atracoes}
    """
    resultados = {}
    for cidade in lista_cidades:
        atracoes = obter_atracoes(cidade)
        resultados[cidade] = atracoes
    return resultados


# ------------------------------------------------------------------
# FUNÇÕES AUXILIARES
# ------------------------------------------------------------------

def ollama_disponivel():
    """
    Verifica se o Ollama está a correr no computador.
    Devolve True se estiver disponível, False caso contrário.
    """
    try:
        resposta = requests.get("http://localhost:11434", timeout=3)
        return resposta.status_code == 200
    except:
        return False


def resposta_demo(cidade):
    """
    Devolve uma resposta de demonstração quando o Ollama não está disponível.
    Útil para desenvolvimento e testes.
    """
    demos = {
        "Lisboa": (
            "1. Torre de Belém: monumento manuelino do século XVI junto ao rio Tejo.\n"
            "2. Mosteiro dos Jerónimos: magnífico mosteiro Património da Humanidade.\n"
            "3. Castelo de São Jorge: fortaleza medieval com vista panorâmica da cidade."
        ),
        "Porto": (
            "1. Livraria Lello: uma das mais belas livrarias do mundo, com escadaria icónica.\n"
            "2. Ribeira: bairro histórico Património da Humanidade junto ao Douro.\n"
            "3. Caves do Vinho do Porto: visita às caves com prova de vinho do Porto."
        ),
        "Faro": (
            "1. Cidade Velha: centro histórico amuralhado com a Sé Catedral.\n"
            "2. Parque Natural da Ria Formosa: laguna costeira com fauna e flora únicas.\n"
            "3. Museu Municipal de Faro: arqueologia e arte regional do Algarve."
        ),
        "Évora": (
            "1. Templo Romano: ruínas do século I, um dos mais bem preservados da Península Ibérica.\n"
            "2. Sé de Évora: catedral medieval com claustro gótico e museu de arte sacra.\n"
            "3. Capela dos Ossos: macabra e fascinante capela decorada com ossos humanos."
        ),
        "Braga": (
            "1. Bom Jesus do Monte: santuário barroco com famosa escadaria e vista panorâmica.\n"
            "2. Sé de Braga: uma das mais antigas catedrais de Portugal, com tesouro histórico.\n"
            "3. Parque Nacional Peneda-Gerês: natureza selvagem a poucos quilómetros da cidade."
        ),
        "Coimbra": (
            "1. Universidade de Coimbra: uma das mais antigas do mundo, Património da Humanidade.\n"
            "2. Biblioteca Joanina: biblioteca barroca do século XVIII, de enorme beleza.\n"
            "3. Mosteiro de Santa Cruz: panteão dos primeiros reis de Portugal."
        ),
        "Viseu": (
            "1. Museu Grão Vasco: um dos melhores museus de arte renascentista portuguesa.\n"
            "2. Sé de Viseu: catedral com fachada barroca e interior manuelino imponente.\n"
            "3. Parque Aquilino Ribeiro: jardim histórico no centro da cidade."
        ),
    }

    # Devolve a resposta específica da cidade, ou uma genérica
    if cidade in demos:
        return demos[cidade]
    else:
        return (
            f"1. Centro histórico de {cidade}: arquitetura e história da cidade.\n"
            f"2. Museu local: coleção de arte e cultura regional.\n"
            f"3. Igreja principal: património arquitetónico e religioso."
        )


# ------------------------------------------------------------------
# TESTE RÁPIDO — corre este ficheiro para testar
# ------------------------------------------------------------------

if __name__ == "__main__":

    print("=== TESTE DO MÓDULO LLM ===")

    # Verifica se o Ollama está disponível
    if ollama_disponivel():
        print("Ollama está a correr!")
        modo = "real"
    else:
        print("Ollama não está a correr — a usar modo de demonstração.")
        modo = "demo"

    # Testa com algumas cidades
    cidades_teste = ["Lisboa", "Porto", "Viseu"]

    for cidade in cidades_teste:
        if modo == "real":
            obter_atracoes(cidade)
        else:
            print(f"\n{'='*50}")
            print(f"  ATRAÇÕES DE {cidade.upper()} (demo)")
            print(f"{'='*50}")
            print(resposta_demo(cidade))
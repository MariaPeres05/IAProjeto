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
from ddgs import DDGS


# ------------------------------------------------------------------
# CONFIGURAÇÃO
# ------------------------------------------------------------------

OLLAMA_URL    = "http://localhost:11434/api/generate"
MODELO        = "llama3.2"   # podes mudar para "mistral" ou outro


# ------------------------------------------------------------------
# FUNÇÃO PRINCIPAL
# ------------------------------------------------------------------

def pesquisar_atracoes_web(cidade):
    """
    Pesquisa na web pelas 3 principais atrações turísticas de uma cidade.
    Devolve uma string com os snippets encontrados para servir de contexto ao LLM.
    """
    print(f"A pesquisar na web por atrações em {cidade}...")
    try:
        with DDGS() as ddgs:
            # Pesquisa por atrações específicas da cidade
            query = f"principais pontos turísticos em {cidade} Portugal centro histórico"
            resultados = ddgs.text(query, max_results=8)
            
            # Combina os snippets num único bloco de texto
            contexto = ""
            for i, r in enumerate(resultados, 1):
                contexto += f"[{i}] {r['body']}\n"
            return contexto if contexto else "Nenhum resultado encontrado."
    except Exception as e:
        print(f"Erro na pesquisa web: {e}")
        return "Erro ao aceder à web para dados em tempo real."


def obter_atracoes(cidade):
    """
    Pergunta ao LLM local quais são as 3 principais atrações de uma cidade,
    usando dados reais pesquisados na web no momento.
    """

    print(f"\n{'='*50}")
    print(f"  ATRAÇÕES DE {cidade.upper()}")
    print(f"{'='*50}")

    # 1. Pesquisa Web em tempo real para obter factos
    contexto_factual = pesquisar_atracoes_web(cidade)

    # 2. Verifica se o Ollama está a correr
    if not ollama_disponivel():
        print("AVISO: Ollama não está a correr.")
        print("A usar resposta de demonstração baseada na pesquisa...")
        # Se o Ollama falhar, podemos tentar formatar o contexto nós mesmos ou usar a demo
        return resposta_demo(cidade)

    # 3. Constrói o prompt com RAG (Retrieval Augmented Generation)
    prompt = f"""Instruções:
- És um guia turístico de Portugal.
- Usa EXCLUSIVAMENTE o 'Contexto Factual' abaixo para listar 3 atrações de {cidade}.
- CRÍTICO: Ignora atrações que o contexto mencione mas que não sejam em {cidade}.
- Escreve TUDO em Português de Portugal (PT-PT) puro. 
- REGRAS PT-PT: Usa "casa de banho" (não "banheiro"), "equipa" (não "time"), "ecrã" (não "tela").
- Usa os nomes oficiais portugueses.
- Para cada atração, escreve uma descrição curta de apenas 1 frase.
- Responde APENAS as 3 linhas no formato pedido.
- NÃO incluas introduções, saudações ou explicações.
- Indica apenas atrações turísticas que se encontrem realmente dentro da cidade pedida.

Contexto Factual:
{contexto_factual}

Formato de Resposta:
1. [Nome da atração]: [descrição curta]
2. [Nome da atração]: [descrição curta]
3. [Nome da atração]: [descrição curta]"""

    print(f"A consultar LLM local ({MODELO}) com dados da web...")

    try:
        # Envia o pedido ao Ollama
        resposta = requests.post(
            OLLAMA_URL,
            json={
                "model":  MODELO,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0  # baixa criatividade para ser mais factual
                }
            },
            timeout=60
        )

        resposta.raise_for_status()
        dados = resposta.json()
        texto = dados.get("response", "").strip()

        # Limpeza e filtragem robusta das 3 linhas
        linhas_brutas = [l.strip() for l in texto.split('\n') if l.strip()]
        linhas_validas = []
        
        for l in linhas_brutas:
            # Aceita linhas que começam por número (ex: "1. " ou "1 - ")
            if l[0].isdigit() and ('.' in l[:3] or '-' in l[:3]):
                linhas_validas.append(l)
            # Se não tem número mas tem ':' (Nome: Descrição), adiciona numeração
            elif ':' in l and len(linhas_validas) < 3:
                linhas_validas.append(f"{len(linhas_validas)+1}. {l}")

        # Se ainda faltarem linhas, tenta usar as primeiras do texto bruto
        if len(linhas_validas) < 3:
            for l in linhas_brutas:
                if len(linhas_validas) >= 3: break
                if l not in linhas_validas:
                    linhas_validas.append(f"{len(linhas_validas)+1}. {l}")
        
        resultado_final = "\n".join(linhas_validas[:3])

        if resultado_final and len(linhas_validas) >= 1:
            print(f"\nResposta do LLM (Baseada em dados reais):\n")
            print(resultado_final)
            return resultado_final
        else:
            print("O LLM não gerou uma resposta válida. A usar demo...")
            return resposta_demo(cidade)

    except Exception as e:
        print(f"ERRO ao consultar LLM: {e}")
        return resposta_demo(cidade)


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
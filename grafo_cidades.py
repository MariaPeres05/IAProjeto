# =============================================================
#  GRAFO DE CIDADES PORTUGUESAS
#  Trabalho Prático Final — Métodos de Procura, OCR e LLM
# =============================================================
#
#  Este ficheiro define:
#   - O grafo de cidades com distâncias reais (Tabela 1)
#   - A heurística h(n): distância em linha reta até Faro (Tabela 2)
#   - Funções auxiliares para consultar o grafo
#
#  NOTA: Todas as ligações são bidirecionais (nos dois sentidos)
# =============================================================


import json
import os

# Caminho para o ficheiro JSON (na mesma pasta que este script)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
JSON_PATH = os.path.join(BASE_DIR, "grafo_cidades.json")

def carregar_dados():
    try:
        with open(JSON_PATH, 'r', encoding='utf-8') as f:
            dados = json.load(f)
            return dados.get("grafo", {}), dados.get("heuristica", {})
    except Exception as e:
        print(f"Erro ao carregar {JSON_PATH}: {e}")
        return {}, {}

# Carregar os dados do JSON
GRAFO, HEURISTICA = carregar_dados()


# ------------------------------------------------------------------
# FUNÇÕES AUXILIARES
# ------------------------------------------------------------------

def obter_vizinhos(cidade):
    """
    Devolve a lista de cidades vizinhas e as respetivas distâncias.
    Exemplo: obter_vizinhos("Aveiro") -> [("Porto", 68), ("Viseu", 95), ...]
    """
    return GRAFO.get(cidade, [])


def obter_heuristica(cidade):
    """
    Devolve a distância em linha reta da cidade até Faro.
    Exemplo: obter_heuristica("Lisboa") -> 195
    """
    return HEURISTICA.get(cidade, float('inf'))


def listar_cidades():
    """
    Devolve uma lista ordenada com todos os nomes de cidades.
    """
    return sorted(GRAFO.keys())


# ------------------------------------------------------------------
# TESTE RÁPIDO — corre este ficheiro diretamente para verificar
# ------------------------------------------------------------------

if __name__ == "__main__":
    print("=== CIDADES DISPONÍVEIS ===")
    cidades = listar_cidades()
    for i, cidade in enumerate(cidades, 1):
        print(f"  {i:2}. {cidade}")

    print("\n=== VIZINHOS DE VISEU ===")
    for vizinho, distancia in obter_vizinhos("Viseu"):
        print(f"  Viseu -> {vizinho}: {distancia} km")

    print("\n=== HEURÍSTICA (dist. linha reta até Faro) ===")
    for cidade in cidades:
        print(f"  {cidade:<20} {obter_heuristica(cidade)} km")
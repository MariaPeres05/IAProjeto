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


# ------------------------------------------------------------------
# TABELA 1 — Ligações entre cidades e distâncias em km
# ------------------------------------------------------------------
# Formato: { "CidadeA": [("CidadeB", distancia), ...], ... }

GRAFO = {
    "Aveiro": [
        ("Porto", 68),
        ("Viseu", 95),
        ("Coimbra", 68),
        ("Leiria", 115),
    ],
    "Braga": [
        ("Viana do Castelo", 48),
        ("Vila Real", 106),
        ("Porto", 53),
    ],
    "Bragança": [
        ("Vila Real", 137),
        ("Guarda", 202),
    ],
    "Beja": [
        ("Évora", 78),
        ("Faro", 152),
        ("Setúbal", 142),
    ],
    "Castelo Branco": [
        ("Coimbra", 159),
        ("Guarda", 106),
        ("Portalegre", 80),
        ("Évora", 203),
    ],
    "Coimbra": [
        ("Aveiro", 68),
        ("Viseu", 96),
        ("Leiria", 67),
        ("Castelo Branco", 159),
    ],
    "Évora": [
        ("Lisboa", 150),
        ("Santarém", 117),
        ("Portalegre", 131),
        ("Setúbal", 103),
        ("Beja", 78),
        ("Castelo Branco", 203),
    ],
    "Faro": [
        ("Setúbal", 249),
        ("Lisboa", 299),
        ("Beja", 152),
    ],
    "Guarda": [
        ("Vila Real", 157),
        ("Viseu", 85),
        ("Bragança", 202),
        ("Castelo Branco", 106),
    ],
    "Leiria": [
        ("Lisboa", 129),
        ("Santarém", 70),
        ("Aveiro", 115),
        ("Coimbra", 67),
    ],
    "Lisboa": [
        ("Santarém", 78),
        ("Setúbal", 50),
        ("Évora", 150),
        ("Leiria", 129),
        ("Faro", 299),
    ],
    "Portalegre": [
        ("Castelo Branco", 80),
        ("Évora", 131),
    ],
    "Porto": [
        ("Aveiro", 68),
        ("Braga", 53),
        ("Viana do Castelo", 71),
        ("Vila Real", 116),
        ("Viseu", 133),
    ],
    "Santarém": [
        ("Leiria", 70),
        ("Lisboa", 78),
        ("Évora", 117),
    ],
    "Setúbal": [
        ("Lisboa", 50),
        ("Évora", 103),
        ("Beja", 142),
        ("Faro", 249),
    ],
    "Viana do Castelo": [
        ("Braga", 48),
        ("Porto", 71),
    ],
    "Vila Real": [
        ("Braga", 106),
        ("Bragança", 137),
        ("Porto", 116),
        ("Guarda", 157),
        ("Viseu", 110),
    ],
    "Viseu": [
        ("Aveiro", 95),
        ("Coimbra", 96),
        ("Porto", 133),
        ("Guarda", 85),
        ("Vila Real", 110),
    ],
}


# ------------------------------------------------------------------
# TABELA 2 — Heurística h(n): distância em linha reta até Faro
# ------------------------------------------------------------------
# Usada pelos algoritmos de procura heurística (Greedy e A*)

HEURISTICA = {
    "Aveiro":           366,
    "Braga":            454,
    "Bragança":         487,
    "Beja":              99,
    "Castelo Branco":   280,
    "Coimbra":          319,
    "Évora":            157,
    "Faro":               0,
    "Guarda":           352,
    "Leiria":           278,
    "Lisboa":           195,
    "Portalegre":       228,
    "Porto":            418,
    "Santarém":         231,
    "Setúbal":          168,
    "Viana do Castelo": 473,
    "Vila Real":        429,
    "Viseu":            363,
}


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
        print(f"  Viseu → {vizinho}: {distancia} km")

    print("\n=== HEURÍSTICA (dist. linha reta até Faro) ===")
    for cidade in cidades:
        print(f"  {cidade:<20} {obter_heuristica(cidade)} km")
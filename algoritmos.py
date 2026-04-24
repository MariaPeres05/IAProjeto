# =============================================================
#  ALGORITMOS DE PROCURA
#  Trabalho Prático Final — Métodos de Procura, OCR e LLM
# =============================================================
#
#  Algoritmos implementados:
#   1. Custo Uniforme (UCS)        — procura cega
#   2. Profundidade Limitada (DLS) — procura cega
#   3. Procura Sôfrega (Greedy)    — procura heurística
#   4. A*                          — procura heurística
#
#  Todos os algoritmos devolvem:
#   - caminho: lista de cidades desde a origem até ao destino
#   - distancia: distância total do caminho em km
#   - iteracoes: lista com o detalhe de cada iteração (para mostrar no ecrã)
# =============================================================

import heapq  # fila de prioridade (heap) — usada em UCS, Greedy e A*
from grafo_cidades import obter_vizinhos, obter_heuristica


# ------------------------------------------------------------------
# 1. CUSTO UNIFORME (UCS)
# ------------------------------------------------------------------
# Expande sempre o nó com menor custo acumulado desde a origem.
# Garante encontrar o caminho mais curto.
# Não usa heurística — só olha para o custo real percorrido.

def custo_uniforme(origem, destino):
    print(f"\n{'='*55}")
    print(f"  CUSTO UNIFORME: {origem} -> {destino}")
    print(f"{'='*55}")

    # A fila guarda: (custo_total, cidade_atual, caminho_percorrido)
    fila = [(0, origem, [origem])]
    visitados = set()
    iteracoes = []
    num_iter = 1

    while fila:
        # Retira o nó com menor custo
        custo, cidade, caminho = heapq.heappop(fila)

        # Se já foi visitado, salta
        if cidade in visitados:
            continue
        visitados.add(cidade)

        # Regista e mostra esta iteração
        info = f"Iteração {num_iter:2} | Cidade: {cidade:<20} | Custo acumulado: {custo} km"
        print(info)
        iteracoes.append(info)
        num_iter += 1

        # Chegámos ao destino!
        if cidade == destino:
            print(f"\n  [OK] Destino encontrado!")
            print(f"  Caminho: {' -> '.join(caminho)}")
            print(f"  Distância total: {custo} km")
            return caminho, custo, iteracoes

        # Expande os vizinhos
        for vizinho, distancia in obter_vizinhos(cidade):
            if vizinho not in visitados:
                novo_custo = custo + distancia
                heapq.heappush(fila, (novo_custo, vizinho, caminho + [vizinho]))

    # Se chegou aqui, não existe caminho
    print("  [!] Não foi encontrado caminho.")
    return None, float('inf'), iteracoes


# ------------------------------------------------------------------
# 2. PROFUNDIDADE LIMITADA (DLS)
# ------------------------------------------------------------------
# Explora em profundidade, mas só até um limite máximo de níveis.
# Se não encontrar dentro do limite, devolve None.
# Não garante o caminho mais curto.

def profundidade_limitada(origem, destino, limite=10):
    print(f"\n{'='*55}")
    print(f"  PROFUNDIDADE LIMITADA: {origem} -> {destino} (limite={limite})")
    print(f"{'='*55}")

    iteracoes = []
    num_iter = [1]  # lista para poder ser alterada dentro da função recursiva

    def dls_recursivo(cidade, caminho, custo, profundidade):
        info = (f"Iteração {num_iter[0]:2} | Cidade: {cidade:<20} | "
                f"Prof: {profundidade} | Custo: {custo} km")
        print(info)
        iteracoes.append(info)
        num_iter[0] += 1

        # Chegámos ao destino!
        if cidade == destino:
            return caminho, custo

        # Atingimos o limite de profundidade
        if profundidade >= limite:
            return None, None

        # Expande os vizinhos
        for vizinho, distancia in obter_vizinhos(cidade):
            if vizinho not in caminho:  # evita ciclos
                resultado, dist_total = dls_recursivo(
                    vizinho,
                    caminho + [vizinho],
                    custo + distancia,
                    profundidade + 1
                )
                if resultado is not None:
                    return resultado, dist_total

        return None, None

    caminho, distancia = dls_recursivo(origem, [origem], 0, 0)

    if caminho:
        print(f"\n  [OK] Destino encontrado!")
        print(f"  Caminho: {' -> '.join(caminho)}")
        print(f"  Distância total: {distancia} km")
    else:
        print(f"\n  [!] Não foi encontrado caminho dentro do limite {limite}.")

    return caminho, distancia, iteracoes


# ------------------------------------------------------------------
# 3. PROCURA SÔFREGA (GREEDY)
# ------------------------------------------------------------------
# Expande sempre o nó com menor valor heurístico h(n),
# ou seja, o que parece estar mais perto do destino.
# Rápida mas não garante o caminho mais curto.
# A heurística usada é a distância em linha reta até Faro.

def procura_sofrega(origem, destino):
    print(f"\n{'='*55}")
    print(f"  PROCURA SÔFREGA (GREEDY): {origem} -> {destino}")
    print(f"{'='*55}")

    # A fila guarda: (heuristica, cidade_atual, caminho, custo_real)
    fila = [(obter_heuristica(origem), origem, [origem], 0)]
    visitados = set()
    iteracoes = []
    num_iter = 1

    while fila:
        h, cidade, caminho, custo = heapq.heappop(fila)

        if cidade in visitados:
            continue
        visitados.add(cidade)

        info = (f"Iteração {num_iter:2} | Cidade: {cidade:<20} | "
                f"h(n)={h} km | Custo real: {custo} km")
        print(info)
        iteracoes.append(info)
        num_iter += 1

        if cidade == destino:
            print(f"\n  [OK] Destino encontrado!")
            print(f"  Caminho: {' -> '.join(caminho)}")
            print(f"  Distância total: {custo} km")
            return caminho, custo, iteracoes

        for vizinho, distancia in obter_vizinhos(cidade):
            if vizinho not in visitados:
                heapq.heappush(fila, (
                    obter_heuristica(vizinho),
                    vizinho,
                    caminho + [vizinho],
                    custo + distancia
                ))

    print("  [!] Não foi encontrado caminho.")
    return None, float('inf'), iteracoes


# ------------------------------------------------------------------
# 4. A*
# ------------------------------------------------------------------
# Combina o custo real g(n) com a heurística h(n): f(n) = g(n) + h(n)
# Garante o caminho mais curto (se a heurística for admissível).
# É o melhor algoritmo dos quatro para este problema.

def a_estrela(origem, destino):
    print(f"\n{'='*55}")
    print(f"  A*: {origem} -> {destino}")
    print(f"{'='*55}")

    # A fila guarda: (f, g, cidade, caminho)
    # f = g + h  |  g = custo real  |  h = heurística
    g_inicial = 0
    h_inicial = obter_heuristica(origem)
    fila = [(g_inicial + h_inicial, g_inicial, origem, [origem])]
    visitados = set()
    iteracoes = []
    num_iter = 1

    while fila:
        f, g, cidade, caminho = heapq.heappop(fila)

        if cidade in visitados:
            continue
        visitados.add(cidade)

        h = obter_heuristica(cidade)
        info = (f"Iteração {num_iter:2} | Cidade: {cidade:<20} | "
                f"g={g} | h={h} | f={f} km")
        print(info)
        iteracoes.append(info)
        num_iter += 1

        if cidade == destino:
            print(f"\n  [OK] Destino encontrado!")
            print(f"  Caminho: {' -> '.join(caminho)}")
            print(f"  Distância total: {g} km")
            return caminho, g, iteracoes

        for vizinho, distancia in obter_vizinhos(cidade):
            if vizinho not in visitados:
                novo_g = g + distancia
                novo_h = obter_heuristica(vizinho)
                novo_f = novo_g + novo_h
                heapq.heappush(fila, (novo_f, novo_g, vizinho, caminho + [vizinho]))

    print("  [!] Não foi encontrado caminho.")
    return None, float('inf'), iteracoes


# ------------------------------------------------------------------
# TESTE RÁPIDO — corre este ficheiro para testar os 4 algoritmos
# ------------------------------------------------------------------

if __name__ == "__main__":
    ORIGEM  = "Braga"
    DESTINO = "Faro"

    print("\n" + "="*55)
    print(f"  TESTE: {ORIGEM} -> {DESTINO}")
    print("="*55)

    # Testa os 4 algoritmos
    caminho1, dist1, _ = custo_uniforme(ORIGEM, DESTINO)
    caminho2, dist2, _ = profundidade_limitada(ORIGEM, DESTINO, limite=10)
    caminho3, dist3, _ = procura_sofrega(ORIGEM, DESTINO)
    caminho4, dist4, _ = a_estrela(ORIGEM, DESTINO)

    # Resumo comparativo
    print("\n" + "="*55)
    print("  RESUMO COMPARATIVO")
    print("="*55)
    resultados = [
        ("Custo Uniforme",        caminho1, dist1),
        ("Profundidade Limitada", caminho2, dist2),
        ("Sôfrega (Greedy)",      caminho3, dist3),
        ("A*",                    caminho4, dist4),
    ]
    for nome, caminho, dist in resultados:
        if caminho:
            print(f"  {nome:<25} {dist:>5} km  |  {' -> '.join(caminho)}")
        else:
            print(f"  {nome:<25}  Sem caminho encontrado")
# =============================================================
#  PROGRAMA PRINCIPAL
#  Trabalho Prático Final — Métodos de Procura, OCR e LLM
# =============================================================
#
#  Este ficheiro junta todos os módulos:
#   1. OCR       — lê a matrícula (login)
#   2. Algoritmos — procura o caminho entre duas cidades
#   3. LLM       — mostra atrações das cidades do caminho
#
#  Para correr o programa:
#    python main.py
# =============================================================

from grafo_cidades import listar_cidades
from algoritmos import custo_uniforme, profundidade_limitada, procura_sofrega, a_estrela
from ocr import login_com_matricula, login_demo
from llm import obter_atracoes, ollama_disponivel


# ------------------------------------------------------------------
# FUNÇÕES DE INTERFACE (menus e input do utilizador)
# ------------------------------------------------------------------

def limpar_ecra():
    """Imprime linhas em branco para 'limpar' o ecrã."""
    print("\n" * 2)


def titulo(texto):
    """Imprime um título formatado."""
    print("\n" + "=" * 55)
    print(f"  {texto}")
    print("=" * 55)


def escolher_cidade(mensagem, cidades):
    """
    Mostra a lista de cidades e pede ao utilizador para escolher uma.

    Parâmetros:
        mensagem (str): texto a mostrar ao utilizador
        cidades (list): lista de cidades disponíveis

    Devolve:
        str: nome da cidade escolhida
    """
    print(f"\n{mensagem}")
    print()

    # Mostra as cidades em 3 colunas para ficar mais compacto
    for i, cidade in enumerate(cidades, 1):
        print(f"  {i:2}. {cidade:<22}", end="")
        if i % 3 == 0:
            print()  # nova linha a cada 3 cidades
    print("\n")

    while True:
        try:
            escolha = input("Introduz o número da cidade: ").strip()
            numero = int(escolha)
            if 1 <= numero <= len(cidades):
                return cidades[numero - 1]
            else:
                print(f"  Número inválido. Escolhe entre 1 e {len(cidades)}.")
        except ValueError:
            print("  Escreve apenas o número da cidade.")


def escolher_algoritmo():
    """
    Mostra o menu de algoritmos e pede ao utilizador para escolher um.

    Devolve:
        int: número do algoritmo escolhido (1 a 4)
    """
    print("\nEscolhe o algoritmo de procura:")
    print()
    print("  --- Procura Cega ---")
    print("  1. Custo Uniforme       (garante o caminho mais curto)")
    print("  2. Profundidade Limitada (explora em profundidade)")
    print()
    print("  --- Procura Heurística ---")
    print("  3. Sôfrega (Greedy)     (rápida, usa distância a Faro)")
    print("  4. A*                   (ótima e eficiente)")
    print()

    while True:
        try:
            escolha = input("Introduz o número do algoritmo (1-4): ").strip()
            numero = int(escolha)
            if 1 <= numero <= 4:
                return numero
            else:
                print("  Número inválido. Escolhe entre 1 e 4.")
        except ValueError:
            print("  Escreve apenas o número do algoritmo.")


def escolher_limite_profundidade():
    """
    Pede ao utilizador o limite de profundidade para o algoritmo DLS.

    Devolve:
        int: limite de profundidade
    """
    print()
    while True:
        try:
            valor = input("Limite de profundidade (recomendado: 10): ").strip()
            if valor == "":
                return 10  # valor por omissão
            numero = int(valor)
            if 1 <= numero <= 50:
                return numero
            else:
                print("  Escolhe um valor entre 1 e 50.")
        except ValueError:
            print("  Escreve apenas um número.")


def mostrar_resultado(caminho, distancia, algoritmo_nome):
    """
    Mostra o resultado final da procura de forma formatada.

    Parâmetros:
        caminho (list): lista de cidades do caminho encontrado
        distancia (float): distância total em km
        algoritmo_nome (str): nome do algoritmo usado
    """
    titulo(f"RESULTADO — {algoritmo_nome}")

    if caminho is None:
        print("  Não foi possível encontrar um caminho.")
        print("  Tenta aumentar o limite de profundidade ou usa outro algoritmo.")
        return

    print(f"\n  Caminho encontrado ({len(caminho)} cidades):")
    print()

    # Mostra o caminho cidade a cidade com setas
    for i, cidade in enumerate(caminho):
        if i < len(caminho) - 1:
            print(f"    {cidade}")
            print(f"       ↓")
        else:
            print(f"    {cidade}  ← destino")

    print()
    print(f"  Distância total: {distancia} km")
    print(f"  Número de cidades: {len(caminho)}")


def mostrar_atracoes_caminho(caminho):
    """
    Mostra as atrações das cidades de origem e destino do caminho.

    Parâmetros:
        caminho (list): lista de cidades do caminho
    """
    if caminho is None or len(caminho) < 2:
        return

    titulo("ATRAÇÕES TURÍSTICAS")

    # Mostra atrações da cidade de origem e de destino
    cidades_a_mostrar = [caminho[0], caminho[-1]]

    # Se o caminho tiver cidades intermédias, pergunta se quer ver mais
    if len(caminho) > 2:
        print(f"\n  O caminho passa por {len(caminho)} cidades.")
        print(f"  A mostrar atrações da origem e do destino.")
        ver_todas = input("\n  Queres ver atrações de todas as cidades? (s/n): ").strip().lower()
        if ver_todas == 's':
            cidades_a_mostrar = caminho

    for cidade in cidades_a_mostrar:
        obter_atracoes(cidade)


def perguntar_continuar():
    """
    Pergunta se o utilizador quer fazer outra procura.

    Devolve:
        bool: True se quiser continuar, False se quiser sair
    """
    print()
    resposta = input("Queres fazer outra procura? (s/n): ").strip().lower()
    return resposta == 's'


# ------------------------------------------------------------------
# PROGRAMA PRINCIPAL
# ------------------------------------------------------------------

def main():
    """Função principal — ponto de entrada do programa."""

    # -------------------------------------------------------
    # ECRÃ DE BOAS-VINDAS
    # -------------------------------------------------------
    titulo("SISTEMA DE PROCURA DE CAMINHOS EM PORTUGAL")
    print()
    print("  Trabalho Prático Final")
    print("  Métodos de Procura, OCR e LLM")
    print()

    # -------------------------------------------------------
    # PASSO 1 — LOGIN COM MATRÍCULA (OCR)
    # -------------------------------------------------------
    titulo("PASSO 1 — LOGIN")
    print()
    print("  Como queres fazer o login?")
    print("  1. Ler matrícula de uma imagem (OCR)")
    print("  2. Introduzir matrícula manualmente")
    print("  3. Modo de demonstração (matrícula de teste)")
    print()

    opcao_login = input("Escolhe uma opção (1/2/3): ").strip()

    if opcao_login == "1":
        caminho_img = input("Caminho para a imagem (ex: imagens/matricula.jpg): ").strip()
        matricula = login_com_matricula(caminho_img)
    elif opcao_login == "2":
        matricula = login_com_matricula()  # pede manualmente dentro da função
    else:
        matricula = login_demo("AA-00-AA")

    if not matricula:
        print("Não foi possível fazer login. A terminar.")
        return

    # -------------------------------------------------------
    # PASSO 2 — VERIFICAR LLM
    # -------------------------------------------------------
    print()
    if ollama_disponivel():
        print("  LLM local (Ollama) disponível.")
    else:
        print("  Ollama não está a correr — atrações em modo de demonstração.")

    # -------------------------------------------------------
    # CICLO PRINCIPAL — permite várias procuras seguidas
    # -------------------------------------------------------
    cidades = listar_cidades()

    continuar = True
    while continuar:

        # ---------------------------------------------------
        # PASSO 3 — ESCOLHER CIDADES
        # ---------------------------------------------------
        titulo("PASSO 2 — ESCOLHER CIDADES")

        origem = escolher_cidade("Cidade de ORIGEM:", cidades)

        # Remove a origem da lista para não poder escolher a mesma
        cidades_destino = [c for c in cidades if c != origem]
        destino = escolher_cidade("Cidade de DESTINO:", cidades_destino)

        print(f"\n  Origem:  {origem}")
        print(f"  Destino: {destino}")

        # ---------------------------------------------------
        # PASSO 4 — ESCOLHER ALGORITMO
        # ---------------------------------------------------
        titulo("PASSO 3 — ESCOLHER ALGORITMO")

        algoritmo = escolher_algoritmo()

        # ---------------------------------------------------
        # PASSO 5 — EXECUTAR O ALGORITMO
        # ---------------------------------------------------
        titulo("PASSO 4 — A PROCURAR CAMINHO...")

        if algoritmo == 1:
            nome = "Custo Uniforme"
            caminho, distancia, _ = custo_uniforme(origem, destino)

        elif algoritmo == 2:
            nome = "Profundidade Limitada"
            limite = escolher_limite_profundidade()
            caminho, distancia, _ = profundidade_limitada(origem, destino, limite)

        elif algoritmo == 3:
            nome = "Sôfrega (Greedy)"
            caminho, distancia, _ = procura_sofrega(origem, destino)

        else:
            nome = "A*"
            caminho, distancia, _ = a_estrela(origem, destino)

        # ---------------------------------------------------
        # PASSO 6 — MOSTRAR RESULTADO
        # ---------------------------------------------------
        mostrar_resultado(caminho, distancia, nome)

        # ---------------------------------------------------
        # PASSO 7 — MOSTRAR ATRAÇÕES (LLM)
        # ---------------------------------------------------
        if caminho:
            print()
            ver_atracoes = input("Queres ver as atrações das cidades? (s/n): ").strip().lower()
            if ver_atracoes == 's':
                mostrar_atracoes_caminho(caminho)

        # ---------------------------------------------------
        # CONTINUAR OU SAIR?
        # ---------------------------------------------------
        continuar = perguntar_continuar()

    # -------------------------------------------------------
    # DESPEDIDA
    # -------------------------------------------------------
    titulo("FIM DO PROGRAMA")
    print(f"\n  Sessão terminada.")
    print(f"  Matrícula registada: {matricula}")
    print(f"\n  Bom trabalho!\n")


# ------------------------------------------------------------------
# PONTO DE ENTRADA
# ------------------------------------------------------------------
# Este bloco garante que o main() só corre quando executas
# este ficheiro diretamente (python main.py)
# e não quando é importado por outro ficheiro.

if __name__ == "__main__":
    main()
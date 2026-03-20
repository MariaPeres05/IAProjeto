# =============================================================
#  MÓDULO OCR — Leitura de Matrícula
#  Trabalho Prático Final — Métodos de Procura, OCR e LLM
# =============================================================
#
#  Este ficheiro:
#   1. Recebe uma imagem com uma matrícula
#   2. Usa EasyOCR para extrair o texto
#   3. Limpa e valida o resultado
#   4. Devolve a matrícula formatada para o login
#
#  INSTALAÇÃO (corre uma vez no terminal do VS Code):
#    pip install easyocr
#    pip install opencv-python
#
#  NOTA: Na primeira execução, o EasyOCR vai descarregar
#        os modelos de linguagem (~100MB). É normal demorar.
# =============================================================

import re
import os

# Tentamos importar o EasyOCR — se não estiver instalado, avisamos
try:
    import easyocr
    EASYOCR_DISPONIVEL = True
except ImportError:
    EASYOCR_DISPONIVEL = False
    print("AVISO: EasyOCR não está instalado.")
    print("Corre no terminal: pip install easyocr")


# ------------------------------------------------------------------
# LEITOR OCR (criado uma vez e reutilizado — é lento inicializar)
# ------------------------------------------------------------------
# ['pt','en'] = reconhece português e inglês
# gpu=False   = usa CPU (não precisas de placa gráfica)

_leitor = None  # variável global para guardar o leitor

def _obter_leitor():
    """Inicializa o leitor OCR apenas uma vez (lazy loading)."""
    global _leitor
    if _leitor is None:
        print("A carregar modelo OCR... (pode demorar na primeira vez)")
        _leitor = easyocr.Reader(['pt', 'en'], gpu=False)
        print("Modelo OCR carregado!")
    return _leitor


# ------------------------------------------------------------------
# FUNÇÕES PRINCIPAIS
# ------------------------------------------------------------------

def ler_matricula(caminho_imagem):
    """
    Lê uma imagem e extrai a matrícula.
    
    Parâmetros:
        caminho_imagem (str): caminho para o ficheiro de imagem
                              Ex: "imagens/minha_matricula.jpg"
    
    Devolve:
        str: matrícula encontrada (ex: "AA-00-AA") 
             ou None se não conseguir ler
    """

    # Verifica se o ficheiro existe
    if not os.path.exists(caminho_imagem):
        print(f"ERRO: Ficheiro não encontrado: {caminho_imagem}")
        return None

    # Verifica se o EasyOCR está instalado
    if not EASYOCR_DISPONIVEL:
        print("ERRO: EasyOCR não está instalado.")
        print("Corre no terminal: pip install easyocr")
        return None

    print(f"\nA ler imagem: {caminho_imagem}")

    try:
        # Obtém o leitor OCR
        leitor = _obter_leitor()

        # Lê a imagem — devolve lista de [coordenadas, texto, confiança]
        resultados = leitor.readtext(caminho_imagem)

        print(f"Texto detetado na imagem:")
        for (coords, texto, confianca) in resultados:
            print(f"  '{texto}' (confiança: {confianca:.0%})")

        # Junta todo o texto detetado
        texto_completo = " ".join([texto for (_, texto, _) in resultados])

        # Tenta extrair uma matrícula válida
        matricula = extrair_matricula(texto_completo)

        if matricula:
            print(f"\nMatrícula reconhecida: {matricula}")
        else:
            print(f"\nNão foi possível identificar uma matrícula válida.")
            print(f"Texto lido: '{texto_completo}'")

        return matricula

    except Exception as e:
        print(f"ERRO ao processar imagem: {e}")
        return None


def extrair_matricula(texto):
    """
    Tenta encontrar um padrão de matrícula portuguesa no texto.

    Formatos aceites:
        Antigo:  AA-00-AA  (ex: AB-12-CD)
        Novo:    00-AA-00  (ex: 12-AB-34)
        Recente: AA-00-00  (ex: AB-12-34)

    O OCR pode usar pontos, espaços ou traços como separadores —
    todos são aceites. Ex: "19.57MT", "19 57 MT", "19-57-MT".

    Parâmetros:
        texto (str): texto bruto lido pelo OCR

    Devolve:
        str: matrícula no formato XX-XX-XX ou None
    """

    # Remove espaços a mais e converte para maiúsculas
    texto = texto.upper().strip()

    # Correções comuns de erros do OCR:
    # O OCR confunde '0' com 'O', 'I' com '1', 'S' com '5', etc.
    # Mas como as matrículas misturam letras e números em posições fixas,
    # deixamos os padrões tratar disso — não alteramos o texto aqui.

    # Separador flexível: aceita traço, ponto, espaço, ou nada
    sep = r'[-.\s]?'

    # Padrões de matrícula portuguesa
    padroes = [
        rf'[A-Z]{{2}}{sep}\d{{2}}{sep}[A-Z]{{2}}',  # AA-00-AA (antigo)
        rf'\d{{2}}{sep}[A-Z]{{2}}{sep}\d{{2}}',      # 00-AA-00 (novo)
        rf'[A-Z]{{2}}{sep}\d{{2}}{sep}\d{{2}}',      # AA-00-00 (recente)
        rf'\d{{2}}{sep}\d{{2}}{sep}[A-Z]{{2}}',      # 00-00-AA (OCR pode baralhar ordem)
    ]

    for padrao in padroes:
        match = re.search(padrao, texto)
        if match:
            matricula_raw = match.group()
            matricula_limpa = normalizar_matricula(matricula_raw)
            return matricula_limpa

    return None


def normalizar_matricula(texto):
    """
    Normaliza uma matrícula para o formato padrão XX-XX-XX.
    Remove espaços, adiciona traços nos sítios certos.
    
    Ex: "AB 12 CD" → "AB-12-CD"
        "AB12CD"   → "AB-12-CD"
    """
    # Remove tudo que não seja letra ou número
    apenas_alfanum = re.sub(r'[^A-Z0-9]', '', texto.upper())

    # Se tiver 6 caracteres, formata com traços
    if len(apenas_alfanum) == 6:
        return f"{apenas_alfanum[0:2]}-{apenas_alfanum[2:4]}-{apenas_alfanum[4:6]}"

    return texto  # devolve como está se não conseguir normalizar


def login_com_matricula(caminho_imagem=None):
    """
    Função principal de login.
    Lê a matrícula da imagem e faz o login no programa.
    
    Se não for fornecida imagem, pede ao utilizador para escrever
    a matrícula manualmente (útil para testes).
    
    Devolve:
        str: matrícula que serve de identificador de sessão
    """
    print("\n" + "="*50)
    print("  LOGIN — LEITURA DE MATRÍCULA")
    print("="*50)

    matricula = None

    # Tenta ler da imagem se foi fornecida
    if caminho_imagem:
        matricula = ler_matricula(caminho_imagem)

    # Se não conseguiu ler da imagem, pede manualmente
    if not matricula:
        print("\nNão foi possível ler a matrícula automaticamente.")
        print("Por favor introduz a matrícula manualmente.")
        matricula_input = input("Matrícula (ex: AB-12-CD): ").strip()
        matricula = normalizar_matricula(matricula_input)

    print(f"\nLogin efetuado com sucesso!")
    print(f"Matrícula registada: {matricula}")
    print("="*50)

    return matricula


# ------------------------------------------------------------------
# MODO DE TESTE SEM IMAGEM REAL
# ------------------------------------------------------------------
# Útil para testar o resto do programa sem precisares de uma foto
# de uma matrícula

def login_demo(matricula_teste="AB-12-CD"):
    """
    Simula um login para testes — não precisa de imagem real.
    Usa isto enquanto desenvolves o projeto.
    
    Devolve:
        str: matrícula de teste
    """
    print("\n" + "="*50)
    print("  LOGIN DEMO (modo de teste)")
    print("="*50)
    print(f"  Matrícula simulada: {matricula_teste}")
    print("="*50)
    return matricula_teste


# ------------------------------------------------------------------
# TESTE RÁPIDO — corre este ficheiro para testar
# ------------------------------------------------------------------

if __name__ == "__main__":

    print("=== TESTE DO MÓDULO OCR ===\n")

    # --- Teste 1: extração de matrícula de texto ---
    print("Teste 1: Extrair matrícula de texto")
    exemplos = [
        "AB-12-CD",          # formato direto
        "ab 12 cd",          # minúsculas e espaços
        "Matrícula: 12-AB-34 do veículo",  # texto à volta
        "AA 00 00",          # recente
        "texto sem matricula",  # sem matrícula
    ]
    for texto in exemplos:
        resultado = extrair_matricula(texto)
        print(f"  Entrada: '{texto}' → Resultado: {resultado}")

    print()

    # --- Teste 2: login demo (sem imagem) ---
    print("Teste 2: Login demo (sem imagem real)")
    matricula = login_demo("XY-99-ZW")
    print(f"  Sessão iniciada para: {matricula}")

    print()

    # --- Teste 3: login com imagem (se existir) ---
    print("Teste 3: Login com imagem real")
    caminho = "imagens/matricula.jpg"
    if os.path.exists(caminho):
        matricula = login_com_matricula(caminho)
    else:
        print(f"  Ficheiro '{caminho}' não encontrado.")
        print(f"  Coloca uma foto de uma matrícula em: imagens/matricula.jpg")
        print(f"  Por agora usa login_demo() para continuar o desenvolvimento.")
# =============================================================
#  SERVIDOR FLASK — API do Website
#  Trabalho Prático Final — Métodos de Procura, OCR e LLM
# =============================================================
#
#  Para correr o website:
#    python app.py
#  Depois abre o browser em: http://localhost:5000
# =============================================================

from flask import Flask, request, jsonify, render_template
import os, base64, tempfile

from grafo_cidades import listar_cidades
from algoritmos import custo_uniforme, profundidade_limitada, procura_sofrega, a_estrela
from ocr import extrair_matricula, normalizar_matricula
from llm import obter_atracoes, ollama_disponivel

app = Flask(__name__)


# ------------------------------------------------------------------
# PÁGINA PRINCIPAL
# ------------------------------------------------------------------

@app.route("/")
def index():
    return render_template("index.html")


# ------------------------------------------------------------------
# API — LISTA DE CIDADES
# ------------------------------------------------------------------

@app.route("/api/cidades")
def api_cidades():
    return jsonify(listar_cidades())


# ------------------------------------------------------------------
# API — EXECUTAR ALGORITMO DE PROCURA
# ------------------------------------------------------------------

@app.route("/api/procurar", methods=["POST"])
def api_procurar():
    dados = request.json
    origem   = dados.get("origem")
    destino  = dados.get("destino")
    algoritmo = dados.get("algoritmo")   # "ucs", "dls", "greedy", "astar"
    limite   = int(dados.get("limite", 10))

    if not origem or not destino or not algoritmo:
        return jsonify({"erro": "Faltam parâmetros"}), 400

    try:
        if algoritmo == "ucs":
            caminho, distancia, iteracoes = custo_uniforme(origem, destino)
            nome = "Custo Uniforme"
        elif algoritmo == "dls":
            caminho, distancia, iteracoes = profundidade_limitada(origem, destino, limite)
            nome = f"Profundidade Limitada (limite={limite})"
        elif algoritmo == "greedy":
            caminho, distancia, iteracoes = procura_sofrega(origem, destino)
            nome = "Sôfrega (Greedy)"
        elif algoritmo == "astar":
            caminho, distancia, iteracoes = a_estrela(origem, destino)
            nome = "A*"
        else:
            return jsonify({"erro": "Algoritmo desconhecido"}), 400

        return jsonify({
            "caminho":   caminho,
            "distancia": distancia,
            "iteracoes": iteracoes,
            "algoritmo": nome,
            "sucesso":   caminho is not None
        })

    except Exception as e:
        return jsonify({"erro": str(e)}), 500


# ------------------------------------------------------------------
# API — ATRAÇÕES DE UMA CIDADE (LLM)
# ------------------------------------------------------------------

@app.route("/api/atracoes", methods=["POST"])
def api_atracoes():
    dados = request.json
    cidade = dados.get("cidade")

    if not cidade:
        return jsonify({"erro": "Cidade não especificada"}), 400

    try:
        texto = obter_atracoes(cidade)
        return jsonify({
            "cidade":   cidade,
            "atracoes": texto,
            "modo":     "real" if ollama_disponivel() else "demo"
        })
    except Exception as e:
        return jsonify({"erro": str(e)}), 500


# ------------------------------------------------------------------
# API — OCR (leitura de matrícula via upload de imagem)
# ------------------------------------------------------------------

@app.route("/api/ocr", methods=["POST"])
def api_ocr():
    dados = request.json
    imagem_b64 = dados.get("imagem")   # imagem em base64

    if not imagem_b64:
        return jsonify({"erro": "Imagem não fornecida"}), 400

    try:
        # Descodifica base64 e guarda num ficheiro temporário
        imagem_bytes = base64.b64decode(imagem_b64)
        with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as f:
            f.write(imagem_bytes)
            caminho_temp = f.name

        # Tenta importar EasyOCR
        try:
            import easyocr
            leitor = easyocr.Reader(['pt', 'en'], gpu=False)
            resultados = leitor.readtext(caminho_temp)
            texto_lido = " ".join([t for (_, t, _) in resultados])
            matricula = extrair_matricula(texto_lido)
        except ImportError:
            texto_lido = "EasyOCR não instalado"
            matricula = None

        os.unlink(caminho_temp)   # apaga ficheiro temporário

        return jsonify({
            "texto_lido": texto_lido,
            "matricula":  matricula,
            "sucesso":    matricula is not None
        })

    except Exception as e:
        return jsonify({"erro": str(e)}), 500


# ------------------------------------------------------------------
# PONTO DE ENTRADA
# ------------------------------------------------------------------

if __name__ == "__main__":
    print("\n" + "="*50)
    print("  SERVIDOR A INICIAR")
    print("="*50)
    print("  Abre o browser em: http://localhost:5000")
    print("="*50 + "\n")
    app.run(debug=True)
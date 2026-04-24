// =============================================================
//  FRONTEND — app.js
//  Lógica do website: login, procura, resultados, atrações
// =============================================================

let matriculaAtual = null;
let caminhoAtual   = null;

// ------------------------------------------------------------------
// INICIALIZAÇÃO
// ------------------------------------------------------------------

document.addEventListener("DOMContentLoaded", () => {
  carregarCidades();
  configurarLogin();
  configurarAlgoritmos();
  configurarProcura();
});


// ------------------------------------------------------------------
// CIDADES — carrega a lista do servidor
// ------------------------------------------------------------------

async function carregarCidades() {
  try {
    const res = await fetch("/api/cidades");
    const cidades = await res.json();

    const selOrig = document.getElementById("select-origem");
    const selDest = document.getElementById("select-destino");

    cidades.forEach(c => {
      selOrig.add(new Option(c, c));
      selDest.add(new Option(c, c));
    });

    // Botão de trocar cidades
    document.getElementById("btn-swap").addEventListener("click", () => {
      const o = selOrig.value, d = selDest.value;
      selOrig.value = d;
      selDest.value = o;
    });

  } catch (e) {
    console.error("Erro a carregar cidades:", e);
  }
}


// ------------------------------------------------------------------
// LOGIN
// ------------------------------------------------------------------

function configurarLogin() {
  const uploadArea  = document.getElementById("upload-area");
  const fileInput   = document.getElementById("file-input");
  const btnManual   = document.getElementById("btn-login-manual");
  const inputManual = document.getElementById("matricula-manual");

  // Drag & drop
  uploadArea.addEventListener("dragover", e => {
    e.preventDefault();
    uploadArea.classList.add("drag");
  });
  uploadArea.addEventListener("dragleave", () => {
    uploadArea.classList.remove("drag");
  });
  uploadArea.addEventListener("drop", e => {
    e.preventDefault();
    uploadArea.classList.remove("drag");
    const file = e.dataTransfer.files[0];
    if (file) processarImagem(file);
  });

  // Seleção de ficheiro via clique
  fileInput.addEventListener("change", (e) => {
    const file = e.target.files[0];
    if (file) {
      // Mostra o nome do ficheiro na área de upload
      uploadArea.querySelector("p").textContent = `Ficheiro: ${file.name}`;
      uploadArea.style.borderColor = "var(--blue)";
      uploadArea.style.background = "var(--blue-bg)";
      processarImagem(file);
      fileInput.value = "";
    }
  });

  // Login manual
  btnManual.addEventListener("click", () => {
    const val = inputManual.value.trim().toUpperCase();
    
    // Regex para os formatos portugueses (AA-00-00, 00-00-AA, 00-AA-00, AA-00-AA)
    const regex = /^([A-Z]{2}-\d{2}-\d{2}|\d{2}-\d{2}-[A-Z]{2}|\d{2}-[A-Z]{2}-\d{2}|[A-Z]{2}-\d{2}-[A-Z]{2})$/;
    
    if (regex.test(val)) {
      fazerLogin(val, "manual");
    } else {
      alert("Formato de matrícula inválido. Usa o formato XX-XX-XX (ex: AA-00-AA).");
    }
  });

  inputManual.addEventListener("keydown", (e) => {
    if (e.key === "Enter") btnManual.click();
  });
}

async function processarImagem(file) {
  const resultBox = document.getElementById("ocr-result");
  const uploadArea = document.getElementById("upload-area");

  // Mostra feedback imediato
  uploadArea.querySelector("p").textContent = `✓ ${file.name}`;
  uploadArea.style.borderColor = "var(--blue)";
  uploadArea.style.background = "var(--blue-bg)";

  resultBox.className = "result-box";
  resultBox.textContent = "A ler matrícula...";
  resultBox.classList.remove("hidden");

  try {
    const base64 = await fileParaBase64(file);

    // Verifica se o base64 foi gerado corretamente
    if (!base64 || base64.length < 10) {
      resultBox.textContent = "Erro: ficheiro inválido ou corrompido.";
      return;
    }

    const res = await fetch("/api/ocr", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ imagem: base64 })
    });

    if (!res.ok) {
      resultBox.textContent = `Erro do servidor: ${res.status}`;
      return;
    }

    const dados = await res.json();

    if (dados.sucesso && dados.matricula) {
      resultBox.textContent = `Texto lido: "${dados.texto_lido}" → Matrícula: ${dados.matricula}`;
      fazerLogin(dados.matricula, "ocr");
    } else {
      resultBox.textContent = `Texto lido: "${dados.texto_lido || "nada"}" — matrícula não reconhecida. Introduz manualmente.`;
      mostrarStatusLogin(false);
    }

  } catch (e) {
    resultBox.textContent = "Erro ao processar imagem: " + e.message;
    console.error(e);
    mostrarStatusLogin(false);
  }
}

function fazerLogin(matricula, modo) {
  matriculaAtual = matricula;
  const badge = document.getElementById("login-status");
  badge.textContent = `Sessão iniciada: ${matricula} (${modo})`;
  badge.className = "status-badge ok";
  badge.classList.remove("hidden");

  // Desbloqueia o passo 2
  document.getElementById("section-procura").classList.remove("locked");
}

function mostrarStatusLogin(ok) {
  const badge = document.getElementById("login-status");
  if (!ok) {
    badge.textContent = "Não foi possível identificar a matrícula. Introduz manualmente.";
    badge.className = "status-badge err";
    badge.classList.remove("hidden");
  }
}

function fileParaBase64(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(reader.result.split(",")[1]);
    reader.onerror = reject;
    reader.readAsDataURL(file);
  });
}


// ------------------------------------------------------------------
// ALGORITMOS — seleção visual
// ------------------------------------------------------------------

function configurarAlgoritmos() {
  const cards = document.querySelectorAll(".algo-card");
  const dlsOpts = document.getElementById("dls-options");

  cards.forEach(card => {
    card.addEventListener("click", () => {
      cards.forEach(c => c.classList.remove("selected"));
      card.classList.add("selected");
      card.querySelector("input").checked = true;
      dlsOpts.classList.toggle("hidden", card.dataset.algo !== "dls");
    });
  });
}


// ------------------------------------------------------------------
// PROCURA
// ------------------------------------------------------------------

function configurarProcura() {
  document.getElementById("btn-procurar").addEventListener("click", executarProcura);
  document.getElementById("btn-atracoes").addEventListener("click", carregarAtracoes);
}

async function executarProcura() {
  const origem   = document.getElementById("select-origem").value;
  const destino  = document.getElementById("select-destino").value;
  const algoritmo = document.querySelector('input[name="algoritmo"]:checked').value;
  const limite   = parseInt(document.getElementById("dls-limite").value) || 10;

  if (!origem || !destino) {
    alert("Escolhe a cidade de origem e de destino.");
    return;
  }
  if (origem === destino) {
    alert("Origem e destino têm de ser cidades diferentes.");
    return;
  }

  const btn = document.getElementById("btn-procurar");
  btn.textContent = "A calcular...";
  btn.disabled = true;

  try {
    const res = await fetch("/api/procurar", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ origem, destino, algoritmo, limite })
    });
    const dados = await res.json();

    if (dados.erro) {
      alert("Erro: " + dados.erro);
      return;
    }

    caminhoAtual = dados.caminho;
    mostrarResultado(dados);

  } catch (e) {
    alert("Erro de ligação ao servidor: " + e.message);
  } finally {
    btn.textContent = "Procurar caminho";
    btn.disabled = false;
  }
}

function mostrarResultado(dados) {
  const sec = document.getElementById("section-resultado");
  sec.classList.remove("hidden");

  // Título
  document.getElementById("resultado-titulo").textContent =
    dados.sucesso ? `Caminho encontrado — ${dados.algoritmo}` : "Sem caminho encontrado";

  // Estatísticas
  document.getElementById("stat-distancia").textContent =
    dados.sucesso ? `${dados.distancia} km` : "—";
  document.getElementById("stat-cidades").textContent =
    dados.caminho ? dados.caminho.length : "—";
  document.getElementById("stat-iteracoes").textContent = dados.iteracoes.length;

  // Caminho visual
  const pathDiv = document.getElementById("path-display");
  pathDiv.innerHTML = "";
  if (dados.caminho) {
    dados.caminho.forEach((cidade, i) => {
      const pill = document.createElement("span");
      pill.className = "path-city" +
        (i === 0 ? " origin" : i === dados.caminho.length - 1 ? " destination" : "");
      pill.textContent = cidade;
      pathDiv.appendChild(pill);

      if (i < dados.caminho.length - 1) {
        const arrow = document.createElement("span");
        arrow.className = "path-arrow";
        arrow.textContent = "→";
        pathDiv.appendChild(arrow);
      }
    });
  } else {
    pathDiv.textContent = "Não foi possível encontrar um caminho.";
  }

  // Iterações
  const listaIter = document.getElementById("iteracoes-list");
  listaIter.innerHTML = "";
  dados.iteracoes.forEach(iter => {
    const div = document.createElement("div");
    div.className = "iter-row" + (iter.includes("✓") ? " found" : "");
    div.textContent = iter;
    listaIter.appendChild(div);
  });

  // Scroll suave para o resultado
  sec.scrollIntoView({ behavior: "smooth", block: "start" });

  // Esconde atrações antigas
  document.getElementById("section-atracoes").classList.add("hidden");
}


// ------------------------------------------------------------------
// ATRAÇÕES (LLM)
// ------------------------------------------------------------------

async function carregarAtracoes() {
  if (!caminhoAtual || caminhoAtual.length === 0) return;

  const sec = document.getElementById("section-atracoes");
  sec.classList.remove("hidden");
  sec.scrollIntoView({ behavior: "smooth" });

  const container = document.getElementById("atracoes-container");
  container.innerHTML = '<div class="loading-spinner">A consultar LLM local...</div>';

  // Mostra atrações da origem e do destino
  const cidades = [caminhoAtual[0], caminhoAtual[caminhoAtual.length - 1]];
  const html = [];

  for (const cidade of cidades) {
    try {
      const res = await fetch("/api/atracoes", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ cidade })
      });
      const dados = await res.json();
      const modo = dados.modo === "demo" ? " <small>(demo)</small>" : "";
      html.push(`
        <div class="atracao-card">
          <div class="atracao-cidade">${cidade}${modo}</div>
          <div class="atracao-texto">${dados.atracoes || "Sem informação disponível."}</div>
        </div>
      `);
    } catch {
      html.push(`<div class="atracao-card"><div class="atracao-cidade">${cidade}</div><div class="atracao-texto">Erro ao carregar.</div></div>`);
    }
  }

  container.innerHTML = `<div class="atracoes-grid">${html.join("")}</div>`;
}


// ------------------------------------------------------------------
// UTILITÁRIOS
// ------------------------------------------------------------------

function mostrarErro(elemId, msg) {
  const el = document.getElementById(elemId);
  el.textContent = msg;
  el.className = "result-box";
  el.classList.remove("hidden");
}
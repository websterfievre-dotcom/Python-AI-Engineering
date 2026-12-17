const byId = (id) => document.getElementById(id);
const upload = byId("document");
const submit = byId("submit");
const samples = [...document.querySelectorAll("[data-example]")];
const labels = {
  ready_for_review: "Pronto para revisão", retake_photo: "Envie outra foto",
  wrong_document: "Documento incorreto",
  identity: "Documento de identidade", receipt: "Recibo", other: "Outro tipo", unknown: "Não identificado",
  readable: "Legível", blurry: "Borrada", cropped: "Cortada", unreadable: "Ilegível",
};
const sampleNames = {
  legivel: "Identidade fictícia legível", borrada: "Identidade fictícia borrada", recibo: "Recibo fictício",
};
let active = null;
let previewUrl = null;
let busy = false;
let configured = false;

function controls() {
  submit.disabled = busy || !active || !configured;
  upload.disabled = busy;
  samples.forEach((button) => { button.disabled = busy; });
}

function show(status, title, message, details = null) {
  byId("result").dataset.status = status;
  byId("outcome").textContent = title;
  byId("message").textContent = message;
  byId("details").hidden = !details;
  if (details) {
    byId("kind").textContent = labels[details.document_type];
    byId("quality").textContent = labels[details.quality];
  }
}

function choose(blob, name) {
  if (previewUrl) URL.revokeObjectURL(previewUrl);
  active = blob;
  previewUrl = blob ? URL.createObjectURL(blob) : null;
  if (previewUrl) byId("preview").src = previewUrl;
  else byId("preview").removeAttribute("src");
  byId("preview-box").hidden = !previewUrl;
  byId("filename").textContent = name;
  if (blob) show("empty", "Imagem selecionada", "Clique em Analisar imagem para continuar.");
  controls();
}

for (const button of samples) {
  button.addEventListener("click", async () => {
    busy = true;
    controls();
    try {
      const key = button.dataset.example;
      const request = await fetch("/examples/" + key);
      if (!request.ok) throw new Error("Não consegui abrir o exemplo.");
      upload.value = "";
      choose(await request.blob(), sampleNames[key]);
    } catch (error) {
      show("error", "Exemplo indisponível", error.message);
    } finally {
      busy = false;
      controls();
    }
  });
}

upload.addEventListener("change", () => {
  const file = upload.files[0];
  if (!file) {
    choose(null, "");
    show("empty", "Nenhuma análise ainda", "Escolha uma imagem para continuar.");
    return;
  }
  const type = file.type || (/\.jpe?g$/i.test(file.name) ? "image/jpeg" : /\.png$/i.test(file.name) ? "image/png" : "");
  if (!["image/png", "image/jpeg"].includes(type) || file.size > 5 * 1024 * 1024) {
    choose(null, "");
    show("error", "Arquivo não aceito", "Escolha um PNG ou JPEG de até 5 MiB.");
    return;
  }
  choose(file.type === type ? file : file.slice(0, file.size, type), file.name);
});

submit.addEventListener("click", async () => {
  if (!active || busy) return;
  busy = true;
  controls();
  show("loading", "Analisando…", "Aguarde a classificação da imagem.");
  try {
    const response = await fetch("/api/triage", {
      method: "POST", headers: { "Content-Type": active.type }, body: active,
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "Não consegui analisar a imagem.");
    show(data.decision, labels[data.decision], data.message, data);
  } catch (error) {
    show("error", "Análise não concluída", error.message);
  } finally {
    busy = false;
    controls();
  }
});

async function loadMode() {
  try {
    const response = await fetch("/api/status");
    if (!response.ok) throw new Error();
    const {mode, configured: ready} = await response.json();
    configured = ready;
    byId("mode").textContent = mode === "demo" ? "Demo offline · sem chaves" : "Modo OpenAI · use imagens fictícias";
    if (!ready) show("error", "Configuração incompleta", "Preencha OPENAI_API_KEY no .env e reinicie o servidor.");
  } catch {
    byId("mode").textContent = "Servidor indisponível";
    show("error", "Erro de conexão", "Verifique o terminal e atualize a página.");
  }
  controls();
}
loadMode();

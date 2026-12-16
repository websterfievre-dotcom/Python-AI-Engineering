"""Transparent deterministic components for credential-free tests."""
import hashlib
import re
import unicodedata

from langchain_core.embeddings import Embeddings

from .schemas import GroundedAnswer, Route

STOP = set(("a ao as como com de da das del do dos e el em en es esse esta eu la las me meu minha "
            "mi na no o os ou uma un una onde para por que se si um quiero puedo cual").split())
HINTS = {
    "hr": {"ferias", "vacaciones", "ausencia", "ausencias", "jornada", "asistencia", "perfil",
           "incorporacion", "incorporacao", "feriado", "licencia", "ferias", "capacitacion"},
    "tech": {"senha", "contrasena", "vpn", "sso", "navegador", "autenticador", "wifi",
             "error", "erro", "carrega", "carregar", "carga", "blanco", "bloqueado", "branca", "abre"},
    "finance": {"contracheque", "nomina", "reembolso", "factura", "fatura", "comprobante",
                "recibos", "viaticos", "gastos", "presupuesto", "orcamento", "pagamento", "pago"},
}


def words(text: str) -> list[str]:
    normalized = "".join(c for c in unicodedata.normalize("NFKD", text.lower())
                         if not unicodedata.combining(c))
    return [w for w in re.findall(r"[a-z0-9]+", normalized) if len(w) > 1 and w not in STOP]


def search_words(text: str) -> list[str]:
    aliases = {"contracheque": "nomina", "contracheques": "nomina", "tela": "pantalla",
               "baixar": "descargar", "senha": "contrasena", "ferias": "vacaciones"}
    return [aliases.get(word, word) for word in words(text)]


class DemoEmbeddings(Embeddings):
    def embed_query(self, text: str) -> list[float]:
        vector = [0.0] * 512
        for word in search_words(text):
            hashed = hashlib.blake2s(word.encode(), digest_size=4).digest()
            vector[int.from_bytes(hashed, "big") % len(vector)] += 1
        return vector

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [self.embed_query(text) for text in texts]


def demo_route(inputs: dict) -> Route:
    question = inputs["question"].lower()
    terms = set(words(question))
    if {"juridica", "judicial", "litigio"}.intersection(terms):
        return Route(department="out_of_scope", confidence=0.9, reason="Legal está fora do escopo.")
    if "contracheque" in terms or "nomina" in terms:
        if ("não abre" in question or "no abre" in question or "tela branca" in question
                or "pantalla" in terms and ("error" in terms or "blanco" in terms)):
            return Route(department="tech", confidence=0.95, reason="A pergunta descreve um erro na tela.")
    ranked = sorted(((len(terms & hints), dept) for dept, hints in HINTS.items()), reverse=True)
    if ranked[0][0] == 0:
        return Route(department="clarify", confidence=0.0, reason="Faltam detalhes sobre a intenção.")
    if ranked[1][0] > 0 or ("pagamento" in terms and terms <= {"tenho", "problema", "pagamento"}):
        return Route(department="clarify", confidence=0.35, reason="Há mais de uma intenção possível.")
    return Route(department=ranked[0][1], confidence=0.9, reason="Regra lexical da demonstração.")


def demo_answer(inputs: dict) -> GroundedAnswer:
    question = set(search_words(inputs["question"]))
    evidence = [(len(question & set(search_words(e["text"]))), e) for e in inputs["evidence"]]
    score, best = max(evidence, key=lambda row: row[0])
    if score == 0:
        return GroundedAnswer(answerable=False, answer="", citations=[])
    return GroundedAnswer(answerable=True, answer=best["text"].split("\n", 1)[-1],
                          citations=[best["id"]])

# Project 6 · Chatbot RAG de soporte para RR. HH.

Nimbus Personas es un SaaS ficticio de recursos humanos. Este chatbot ayuda al equipo de soporte a encontrar respuestas en su manual de preguntas frecuentes sobre contraseñas, vacaciones, nómina, asistencia y otros procesos. En vez de pedir al modelo que conteste de memoria, el programa recupera pasajes del manual, se los entrega como evidencia y devuelve las fuentes junto con la respuesta. Si no hay evidencia suficiente, se abstiene. Los datos incluidos son de estudio; no contienen datos de empleados reales.

## Inicio rápido en Windows

1. Abre la terminal en la raíz del repositorio y entra al proyecto:
   ```powershell
   cd project/project6
   py -m pip install -r requirements.txt
   ```
   Se requiere Python 3.10+. Puedes usar `python` si `py` no está disponible. La primera ejecución del tokenizador puede descargar su vocabulario; las demos posteriores no llaman a OpenAI.
2. **Demo, sin clave ni cargos de API:**
   ```powershell
   py -m src.build_index --demo
   py main.py --demo "¿Puedo descargar mis recibos de nómina en PDF?"
   ```
3. **Modo real:** dentro de **project6**, copia `.env.example` como **`.env`**, abre la copia y pega tu clave después de `OPENAI_API_KEY=`. No pegues la clave en `.env.example`. Puedes usar la misma clave de tu Project 5 si tiene acceso a los modelos. El repositorio ignora `.env`; si una variable ya existe en el terminal, tiene prioridad sobre el archivo.
   ```powershell
   py -m src.build_index
   py main.py "¿Puedo descargar mis recibos de nómina en PDF?" --output outputs/local_answer.json
   ```

El modo real envía el documento a la [API de embeddings de OpenAI](https://developers.openai.com/api/reference/resources/embeddings/methods/create) al indexar y envía la pregunta más los pasajes recuperados al modelo en cada consulta. Requiere Internet, acceso al modelo y crédito de API. No lo uses con información privada de una empresa sin autorización. En lugar de `.env`, Linux/macOS permite `export OPENAI_API_KEY=...` en tu sesión. Usa `EMBEDDING_MODEL` y `CHAT_MODEL` para cambiar los modelos. Si cambias el modelo de embeddings, reconstruye el índice.

## Entrada y salida

Pregunta: **¿Puedo descargar mis recibos de nómina en PDF?**

```json
{
  "user_question": "¿Puedo descargar mis recibos de nómina en PDF?",
  "system_answer": "Sí, puedes descargar tus propios recibos de nómina en PDF una vez publicados. Fuentes: [faq-008]",
  "chunks_related": [
    {"id": "faq-007", "title": "Recibos de nómina: descargar PDF", "text": "…", "tokens": 124, "similarity": 0.708683},
    {"id": "faq-008", "title": "Recibos de nómina: permisos y formato", "text": "…", "tokens": 121, "similarity": 0.68516}
  ]
}
```

El JSON real está indentado en UTF-8 e incluye el texto completo del contexto recuperado. Con `--human` se muestra una vista resumida del terminal; `--output` sigue guardando el JSON completo. Las citas que aparecen en `system_answer` identifican los pasajes que respaldan la respuesta. Consulta las tres [salidas completas de la demo](outputs/sample_queries.json). Están marcadas como demo en las [métricas asociadas](outputs/retrieval_metrics.json); no son respuestas generadas por OpenAI.

## Cómo funciona

- **Indexación:** [src/build_index.py](src/build_index.py) lee [el documento UTF-8](data/faq_document.txt), aplica el [chunking](src/chunking.py), obtiene un vector por fragmento y guarda textos, IDs y vectores en JSON. El manual tiene 1.793 palabras y 24 chunks de 106 a 128 tokens. La prueba verifica que concatenarlos reproduce todo el documento decodificado.
- **Chunking:** prioriza los encabezados de FAQ y conserva los párrafos relacionados en la misma unidad. Divide las secciones largas cerca de espacios, con objetivo de 350 tokens, y combina fragmentos cortos. Límite: 50–500 tokens medidos con `cl100k_base`. Así los pasos de un procedimiento suelen viajar juntos al modelo.
- **Consulta:** [src/query.py](src/query.py) genera el embedding con el modelo del índice; [src/vector_store.py](src/vector_store.py) hace **k-NN exacto por coseno**. El producto punto de vectores normalizados es el coseno. Se eligió el método exacto porque el corpus es pequeño y permite reproducir cada resultado. Para un corpus voluminoso, una base vectorial y ANN serían alternativas.
- **Generación:** [src/rag.py](src/rag.py) pasa al LLM solo los pasajes recuperados y verifica sus IDs de cita contra los del contexto. `--top-k` acepta de 2 a 5 (por defecto 2). `--min-similarity` controla el filtro (0.30 real; 0.13 demo); si pasan menos de dos pasajes, el chatbot se abstiene y devuelve una lista vacía. El umbral es un punto de partida, no un valor calibrado.
- **Transparencia:** es RAG porque recupera evidencia antes de redactar. Se puede actualizar el manual y reconstruir el índice sin reentrenar el modelo. El JSON de salida mantiene exactamente tres claves. La demo usa vectores de palabras con hashing y extrae una frase: sirve para practicar y probar el flujo, no sustituye las pruebas con embeddings semánticos y el LLM.

## Pruebas, recuperación y bonus

```powershell
py -m unittest discover -s tests -v
py -m src.benchmark --demo
```

Las 14 pruebas cubren integridad y tamaño de los chunks, conteo de embeddings, persistencia, recuperación, formato JSON, citas inválidas, abstención, filtro de instrucciones directas y el contrato del evaluador. En los tres casos etiquetados, la demo recuperó 6 de 6 pasajes relevantes (precisión del 100 % en **esta muestra pequeña**, no en preguntas nuevas). El benchmark comprueba ≥80 % y entre 2 y 5 pasajes por pregunta. Tras indexar en modo real, usa `py -m src.benchmark` para medir ese modo; hace tres consultas reales.

**Evaluador opcional:** tras crear `outputs/local_answer.json` con una consulta real, ejecuta `py -m src.evaluate outputs/local_answer.json`. Devuelve `score` (entero 0–10) y `reason` (al menos 50 caracteres). Evalúa relevancia de pasajes, fidelidad y completitud. Usa una llamada adicional y no altera el JSON de consulta. Es un indicador, no sustituye la revisión humana. Las muestras incluidas y las pruebas no requieren una clave ni validan cargos o disponibilidad en una cuenta real.

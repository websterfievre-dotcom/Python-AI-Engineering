"""Offline simulator for the four fixtures. Uses text fixtures, not OCR."""
import json
import re

from .image_parser import InputError
from .models import ClauseLink, ParsedContract


def sections(text):
    heading = re.compile(r"^(\d+)\. (.+)$", re.MULTILINE)
    matches = list(heading.finditer(text))
    return {
        match[1]: (match[2], text[match.end():matches[i + 1].start() if i + 1 < len(matches) else len(text)]
                   .strip().split("\n\n", 1)[0])
        for i, match in enumerate(matches)
    }


class DemoGateway:
    def __init__(self, trace):
        from pathlib import Path
        ROOT = Path(__file__).resolve().parents[1]

        self.trace = trace
        self.known = json.loads((ROOT / "data/test_contracts/transcriptions.json").read_text(encoding="utf-8"))

    def transcribe(self, scan, stage):
        with self.trace.stage(stage, scan.metadata()) as update:
            item = self.known.get(scan.sha256)
            if item is None:
                raise InputError("--demo aceita somente as quatro imagens originais incluídas em data/test_contracts/.")
            parsed = ParsedContract(text=item["text"], unreadable_regions=item["unreadable_regions"])
            update(output=self.trace.payload(parsed.model_dump(mode="json")))
            return parsed

    def contextualize(self, documents, _prompt, schema):
        original, amendment = (sections(documents[k].text) for k in ("original", "amendment"))
        full = "sustituye íntegramente" in documents["amendment"].text
        with self.trace.stage("contextualization_agent", self.trace.payload({k: d.text for k, d in documents.items()})) as update:
            mapped = schema(
                document_relation="Contrato original y adenda simulados",
                comparable=documents["original"].text.splitlines()[1].split(" · ")[1]
                == documents["amendment"].text.splitlines()[1].split(" · ")[1],
                coverage="full" if full else "partial",
                clause_links=[
                    ClauseLink(original_section=n if n in original else None,
                               amendment_section=n if n in amendment else None,
                               topic=(amendment.get(n) or original[n])[0], purpose="Cláusula del documento")
                    for n in dict.fromkeys([*original, *amendment])
                ],
            )
            update(output=self.trace.payload(mapped.model_dump(mode="json")))
            return mapped

    def extract(self, bundle, _prompt, schema):
        original, amendment = (sections(bundle["documents"][k].text) for k in ("original", "amendment"))
        mapped = bundle["context_map"]
        with self.trace.stage("extraction_agent", self.trace.payload(mapped.model_dump(mode="json"))) as update:
            changed, topics, lines = [], [], []
            for link in mapped.clause_links:
                old = original.get(link.original_section)
                new = amendment.get(link.amendment_section)
                if old == new or (new is None and mapped.coverage != "full"):
                    continue
                n = link.amendment_section or link.original_section
                label = f"{n}. {link.topic}"
                if old is None:
                    line = f"ADICIÓN ({label}): {new[1]}"
                elif new is None:
                    line = f"ELIMINACIÓN ({label}): {old[1]}"
                else:
                    line = f"MODIFICACIÓN ({label}): antes: {old[1]} Ahora: {new[1]}"
                changed.append(n)
                topics.append(link.topic)
                lines.append(line)
            report = schema(sections_changed=changed, topics_touched=topics,
                            summary_of_the_change="\n".join(lines) or "No se detectaron cambios sustanciales.")
            update(output=self.trace.payload(report.model_dump(mode="json")))
            return report

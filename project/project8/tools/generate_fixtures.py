"""Render the four synthetic reference documents; a TTF font is only needed to regenerate."""
import argparse
import hashlib
import json
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parents[1] / "data" / "test_contracts"
DOCS = {
    "simple_original": """CONTRATO DE SERVICIOS | SIMULADO
LegalMove · Caso 1 · Original

1. Servicio
La empresa prestará mantenimiento remoto de software.
2. Honorarios
El cliente abonará USD 800 al mes, con vencimiento el día 10 de cada mes.
3. Canal de atención
Las solicitudes de soporte se enviarán por correo electrónico.""",
    "simple_amendment": """ADENDA DE HONORARIOS | SIMULADA
LegalMove · Caso 1 · Adenda parcial

Esta adenda sustituye únicamente la cláusula 2 del contrato de servicios.
2. Honorarios
El cliente abonará USD 950 al mes, con vencimiento el día 15 de cada mes.

El resto del contrato permanece sin cambios.""",
    "complex_original": """ACUERDO DE CONFIDENCIALIDAD | SIMULADO
LegalMove · Caso 2 · Original

1. Objeto
Las partes protegerán la información técnica intercambiada en el proyecto.
2. Alcance territorial
El acuerdo se aplica únicamente en Argentina.
3. Restricción de uso
Se prohíbe usar la información para pruebas internas.
4. Vigencia
El acuerdo tendrá una vigencia de 24 meses.""",
    "complex_amendment": """ACUERDO DE CONFIDENCIALIDAD | SIMULADO
LegalMove · Caso 2 · Versión consolidada

Esta versión sustituye íntegramente el acuerdo original y elimina expresamente la cláusula 3.
1. Objeto
Las partes protegerán la información técnica intercambiada en el proyecto.
2. Alcance territorial
El acuerdo se aplica en Argentina y Uruguay.
4. Vigencia
El acuerdo tendrá una vigencia de 24 meses.
5. Incidentes de seguridad
Las partes notificarán incidentes de seguridad dentro de 48 horas.""",
}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--font", default="DejaVuSans.ttf")
    args = parser.parse_args()
    fonts = [ImageFont.truetype(args.font, size) for size in (27, 23, 24)]
    OUT.mkdir(parents=True, exist_ok=True)
    transcriptions = {}
    for name, content in DOCS.items():
        image = Image.new("L", (1000, 660), 255)
        draw = ImageDraw.Draw(image)
        draw.rectangle((0, 0, 999, 11), fill=35)
        y = 40
        for i, line in enumerate(content.splitlines()):
            for part in textwrap.wrap(line, width=71) or [""]:
                draw.text((48, y), part, font=fonts[min(i, 2)], fill=20 if i != 1 else 85)
                y += 31
        draw.line((48, 600, 952, 600), fill=175)
        draw.text((48, 615), "Material de prueba ficticio · LegalMove", font=fonts[1], fill=85)
        path = OUT / f"{name}.png"
        image.save(path, optimize=True)
        transcriptions[hashlib.sha256(path.read_bytes()).hexdigest()] = {
            "file": path.name, "text": content, "unreadable_regions": []
        }
    (OUT / "transcriptions.json").write_text(json.dumps(transcriptions, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()

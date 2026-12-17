"""Render synthetic examples. None resembles a specific government ID."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = Path(__file__).resolve().parents[1] / "data" / "examples"


def font(size):
    try:
        return ImageFont.truetype("DejaVuSans.ttf", size)
    except OSError:
        return ImageFont.load_default(size=size)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    image = Image.new("RGB", (740, 440), "#e9ecee")
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((28, 24, 712, 416), fill="#eff8f5", outline="#154c47", width=4, radius=24)
    draw.text((60, 51), "CARTÃO DE IDENTIDADE FICTÍCIO", fill="#154c47", font=font(28))
    draw.text((60, 95), "DEMONSTRAÇÃO • SEM VALIDADE", fill="#a02b22", font=font(21))
    draw.rounded_rectangle((62, 145, 248, 337), radius=18, fill="#bbd9d3")
    draw.ellipse((125, 173, 185, 233), fill="#40685e")
    draw.rounded_rectangle((102, 237, 208, 307), radius=24, fill="#40685e")
    draw.text((281, 168), "Nome: Pessoa de Exemplo", fill="#172b28", font=font(24))
    draw.text((281, 217), "Ambiente de treinamento", fill="#172b28", font=font(22))
    draw.text((281, 274), "Foto ilustrativa", fill="#172b28", font=font(21))
    draw.text((62, 367), "Material sintético • Nenhum dado pessoal real", fill="#154c47", font=font(19))
    image.save(OUT / "identidade_legivel.png", optimize=True)
    image.filter(ImageFilter.GaussianBlur(8)).quantize(colors=48).save(OUT / "identidade_borrada.png", optimize=True)

    receipt = Image.new("RGB", (620, 430), "#f1eee9")
    draw = ImageDraw.Draw(receipt)
    draw.rectangle((64, 18, 556, 412), fill="white", outline="#5b544d", width=3)
    for y, message, size in [
        (44, "RECIBO DE EXEMPLO", 28),
        (88, "CAFÉ FICTÍCIO • DEMONSTRAÇÃO", 20),
        (174, "1 café                         R$ 5,00", 24),
        (220, "1 pão                         R$ 4,00", 24),
        (275, "TOTAL                         R$ 9,00", 24),
        (352, "SEM VALOR FISCAL", 21),
    ]:
        draw.text((100, y), message, fill="#34312b", font=font(size))
    draw.line((100, 138, 520, 138), fill="#888777", width=2)
    receipt.save(OUT / "recibo.png", optimize=True)


if __name__ == "__main__":
    main()

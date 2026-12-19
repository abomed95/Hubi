"""Generate FICTITIOUS demo screenshots (SYNTHETIC) for the video demo: docs/demo_assets/*.png"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parents[1] / "docs" / "demo_assets"
SAMPLES = {
    "sms_pin_SYNTHETIQUE.png": ["D-Cash Service client", "Votre compte sera bloqué aujourd'hui.",
                                "Envoyez le code PIN reçu par SMS", "au +253 99 12 34 56 immédiatement."],
    "sms_colis_SYNTHETIQUE.png": ["PosteDJ", "Votre colis est bloqué à la douane.", "Payez 1 500 FDJ de frais ici :",
                                  "http://postedj-track.invalid/pay"],
}


def _font(size: int):
    for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
              "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"):
        if Path(f).exists():
            return ImageFont.truetype(f, size)
    return ImageFont.load_default(size=size)


def bubble(lines: list[str], path: Path) -> None:
    font = _font(30)
    small = _font(20)
    img = Image.new("RGB", (900, 120 + 50 * len(lines)), (236, 229, 221))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((30, 30, 870, 60 + 50 * len(lines)), radius=24, fill="white")
    for i, line in enumerate(lines):
        d.text((60, 50 + 50 * i), line, fill="black", font=font)
    d.text((60, 75 + 50 * len(lines)), "EXEMPLE FICTIF - SYNTHETIQUE", fill=(150, 0, 0), font=small)
    img.save(path)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name, lines in SAMPLES.items():
        bubble(lines, OUT / name)
        print(OUT / name)

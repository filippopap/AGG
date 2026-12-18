#!/usr/bin/env python3
"""Prepara immagini di carte per MakePlayingCards (MPC).

Installazione: py -m pip install Pillow
Avvio: py MPC_Safe_Area.py
CLI: py MPC_Safe_Area.py "C:\\Carte" --dpi 600 --mode safe

Dimensioni di riferimento (pixel a 300 DPI, comprensive di bleed):
  standard 63 x 88 mm: 816 x 1110
  traditional 63.5 x 88.9 mm: 822 x 1122
MPC indica 36 px di bleed e 36 px di safe margin per lato a 300 DPI.
Fonte: https://www.makeplayingcards.com/pops/faq-photo.html
Verificare il modello effettivamente selezionato sul sito prima dell'ordine.
"""
from pathlib import Path
import argparse
import sys
import io

try:
    from PIL import Image, ImageOps, ImageDraw, ImageColor, ImageCms
except ImportError:
    print("Installa Pillow con: py -m pip install Pillow")
    sys.exit(1)

SIZES = {"standard": (816, 1110), "traditional": (822, 1122)}
EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff"}

def select_folder():
    import tkinter as tk
    from tkinter import filedialog
    root = tk.Tk()
    root.withdraw()
    try:
        return filedialog.askdirectory(title="Seleziona la cartella con le carte originali")
    finally:
        root.destroy()

def read_rgb(path, background):
    with Image.open(path) as source:
        if getattr(source, "n_frames", 1) != 1:
            raise ValueError("Immagine animata o multipagina non supportata")
        source = ImageOps.exif_transpose(source)
        alpha = source.convert("RGBA").getchannel("A")
        rgb = source.convert("RGB")
        profile = source.info.get("icc_profile")
        if profile:
            try:
                native = source if source.mode in ("RGB", "CMYK", "LAB") else rgb
                rgb = ImageCms.profileToProfile(
                    native, ImageCms.ImageCmsProfile(io.BytesIO(profile)),
                    ImageCms.createProfile("sRGB"), outputMode="RGB")
            except Exception:
                print(f"  Avviso: profilo colore non convertibile in {path.name}.")
        base = Image.new("RGB", source.size, background)
        base.paste(rgb, mask=alpha)
        return base

def geometry(card_size, dpi):
    scale = dpi / 300
    width, height = (round(n * scale) for n in SIZES[card_size])
    margin = round(36 * scale)
    return width, height, margin

def prepare(image, width, height, margin, mode, color, extend):
    # La modalità safe evita che qualsiasi pixel dell'originale
    # cada nella zona di tolleranza; bleed protegge solo il taglio nominale.
    inset = margin * (2 if mode == "safe" else 1)
    available = (width - 2 * inset, height - 2 * inset)
    factor = min(available[0] / image.width, available[1] / image.height)
    target = tuple(max(1, round(n * factor)) for n in image.size)
    content = image.resize(target, Image.Resampling.LANCZOS)
    x, y = (width - content.width) // 2, (height - content.height) // 2
    canvas = Image.new("RGB", (width, height), color)
    if extend:
        # Estende i pixel perimetrali senza specchiare le scritte.
        # Per cornici complesse il nero uniforme può avere un aspetto migliore.
        w, h = content.size
        left, right = x, width - x - w
        top, bottom = y, height - y - h
        if left:
            canvas.paste(content.crop((0, 0, 1, h)).resize((left, h)), (0, y))
        if right:
            canvas.paste(content.crop((w-1, 0, w, h)).resize((right, h)), (x+w, y))
        canvas.paste(content, (x, y))
        if top:
            canvas.paste(canvas.crop((0, y, width, y+1)).resize((width, top)), (0, 0))
        if bottom:
            canvas.paste(canvas.crop((0, y+h-1, width, y+h)).resize((width, bottom)), (0, y+h))
    else:
        canvas.paste(content, (x, y))
    return canvas, (x, y, x + content.width, y + content.height), factor

def proof(canvas, margin, path, dpi):
    """Solo file di verifica: VERDE = taglio nominale, ROSSO = safe area."""
    image = canvas.copy()
    draw = ImageDraw.Draw(image)
    w, h = image.size
    line = max(2, round(2 * dpi / 300))
    for inset, color in [(margin, "#49d65c"), (2 * margin, "#ff4141")]:
        box = (inset, inset, w - inset - 1, h - inset - 1)
        draw.rectangle(box, outline=color, width=line)
    image.thumbnail((900, 1200), Image.Resampling.LANCZOS)
    image.save(path, format="PNG")

def main(argv=None):
    p = argparse.ArgumentParser(description="Aggiunge bleed e zona di sicurezza per MPC, senza tagliare le immagini originali.")
    p.add_argument("input", nargs="?", default="./", help="Cartella con le carte; se omessa si apre la selezione grafica.")
    p.add_argument("--output", help="Cartella destinazione (default: MPC_pronte dentro input).")
    p.add_argument("--dpi", type=int, choices=(300, 600, 900, 1200), default=600)
    p.add_argument("--size", choices=SIZES, default="standard", help="standard=63x88; traditional=63.5x88.9")
    p.add_argument("--mode", choices=("safe", "bleed"), default="safe",
                   help="safe: tutta la carta nella safe area; bleed: meno bordo, non garantisce il margine interno.")
    p.add_argument("--border", choices=("black", "edge"), default="black",
                   help="black: tinta uniforme; edge: estensione dei pixel sul bordo.")
    p.add_argument("--color", default="#000000", help="Colore di fondo in formato esadecimale; default nero.")
    args = p.parse_args(argv)
    try:
        color = ImageColor.getrgb(args.color)
        if len(color) != 3:
            raise ValueError("colore con trasparenza")
    except ValueError:
        p.error("Colore non valido: usa per esempio #000000")
    folder = args.input or select_folder()
    if not folder:
        print("Operazione annullata.")
        return 0
    source = Path(folder).expanduser().resolve()
    if not source.is_dir():
        p.error(f"Cartella non trovata: {source}")
    output = Path(args.output).expanduser().resolve() if args.output else source / "MPC_pronte"
    if output == source:
        p.error("La destinazione deve essere diversa dalla cartella originale.")
    files = sorted((f for f in source.iterdir() if f.is_file() and f.suffix.lower() in EXTENSIONS),
                   key=lambda f: f.name.casefold())
    if not files:
        print("Nessuna immagine supportata trovata.")
        return 1
    output.mkdir(parents=True, exist_ok=True)
    control = output / "_CONTROLLO_NON_CARICARE"
    control.mkdir(exist_ok=True)
    width, height, margin = geometry(args.size, args.dpi)
    print(f"Formato: {args.size}, {width} x {height} px, {args.dpi} DPI")
    print(f"Bleed: {margin} px/lato | limite safe: {margin*2} px dal bordo file")
    print(f"Modalità: {args.mode} | Cartella: {output}\n")
    done = skipped = errors = 0
    profile = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()
    for path in files:
        dest = output / (path.stem + ".png")
        if dest.exists():
            skipped += 1
            print(f"SALTATA (file già esistente): {dest.name}")
            continue
        try:
            image = read_rgb(path, color)
            if image.width > image.height:
                raise ValueError("Immagine orizzontale: ruotarla prima dell'elaborazione")
            canvas, bounds, factor = prepare(image, width, height, margin, args.mode, color, args.border == "edge")
            # Scrittura temporanea per evitare PNG incompleti se il salvataggio fallisce.
            tmp = dest.with_suffix(".png.tmp")
            try:
                canvas.save(tmp, format="PNG", dpi=(args.dpi, args.dpi), icc_profile=profile)
                tmp.replace(dest)
            finally:
                if tmp.exists():
                    tmp.unlink()
            done += 1
            print(f"OK: {path.name} -> {dest.name} | contenuto {bounds[2]-bounds[0]} x {bounds[3]-bounds[1]} px"
                  + (" | sorgente ingrandita (nessun nuovo dettaglio)" if factor > 1.01 else ""))
            if done == 1:
                proof(canvas, margin, control / "ANTEPRIMA_LINEE.png", args.dpi)
        except Exception as exc:
            errors += 1
            print(f"ERRORE: {path.name}: {exc}")
    print(f"\nCompletato: {done} nuove carte, {skipped} saltate, {errors} errori.")
    print("Carica su MPC solo i PNG nella cartella MPC_pronte, non la sottocartella di controllo.")
    print("Controllo: verde = taglio nominale, rosso = limite della safe area.")
    return 1 if errors else 0

if __name__ == "__main__":
    try:
        status = main()
    except Exception as exc:
        print(f"Errore: {exc}")
        status = 1
    if len(sys.argv) == 1 and sys.platform == "win32":
        try:
            input("\nPremi Invio per chiudere...")
        except EOFError:
            pass
    sys.exit(status)

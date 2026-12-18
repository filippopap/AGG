from pathlib import Path
import json, sys, re, unicodedata
from collections import Counter, defaultdict
try:
    from PIL import Image, ImageOps
except ImportError:
    sys.exit("Installa Pillow: py -m pip install Pillow")
ROOT = Path(__file__).resolve().parent
# Dizionario di traduzione: solo il nome originale, mai il nome personalizzato.
NAME_MAP = {'Abstergo Entertainment': 'Abstergo Entertainment',
 'Acquifonte': 'Fountainport',
 'All Is Dust': 'All Is Dust',
 'Ancient Stone Idol': 'Ancient Stone Idol',
 'Arcane Lighthouse': 'Arcane Lighthouse',
 'Archivio dell’Edro': 'Hedron Archive',
 'Baxter Building': 'Baxter Building',
 'Blast Zone': 'Blast Zone',
 'Blasted Landscape': 'Blasted Landscape',
 "Bonders' Enclave": "Bonders' Enclave",
 'Buried Ruin': 'Buried Ruin',
 'Calice Infinito': 'Everflowing Chalice',
 'Campo Base dei Conquistadores': "Conqueror's Foothold",
 'Castello di Destino': 'Castle Doom',
 'Castle Doom': 'Castle Doom',
 'Caveau dei Fomori': 'Fomori Vault',
 'Caverna di Urza': "Urza's Cave",
 'Centrale Energetica di Urza': "Urza's Power Plant",
 'Chiave Multiforme': 'Manifold Key',
 'Chiave delle Nuvole': 'Cloud Key',
 'Chiave delle Selenargento': 'Moonsilver Key',
 'Chimil, the Inner Sun': 'Chimil, the Inner Sun',
 'Cityscape Leveler': 'Cityscape Leveler',
 'Cloud Key': 'Cloud Key',
 "Collector's Vault": "Collector's Vault",
 'Collettore di Rottami': 'Scrap Trawler',
 'Colosso di Metallo Lavorato': 'Metalwork Colossus',
 'Comando di Kozilek': "Kozilek's Command",
 "Conqueror's Foothold": "Conqueror's Foothold",
 "Conqueror's Galleon": "Conqueror's Galleon",
 'Crawling Barrens': 'Crawling Barrens',
 'Darksteel Citadel': 'Darksteel Citadel',
 'Defense Grid': 'Defense Grid',
 'Desecrate Reality': 'Desecrate Reality',
 'Dinamo Thran': 'Thran Dynamo',
 'Distesa': 'Wastes',
 'Distesa Innevata': 'Snow-Covered Wastes',
 'Distese Striscianti': 'Crawling Barrens',
 'Dreamstone Hedron': 'Dreamstone Hedron',
 'Echi dell’Eternità': 'Echoes of Eternity',
 'Echoes of Eternity': 'Echoes of Eternity',
 'Edro della Pietra Onirica': 'Dreamstone Hedron',
 'Eldrazi Monument': 'Eldrazi Monument',
 'Enclave dei Vincolatori': "Bonders' Enclave",
 'Errante Portaturbinanti': 'Hangarback Walker',
 'Everflowing Chalice': 'Everflowing Chalice',
 'Expedition Map': 'Expedition Map',
 'Fabbrica di Urza': "Urza's Factory",
 'Famiglio di Jhoira': "Jhoira's Familiar",
 'Faro Arcano': 'Arcane Lighthouse',
 'Fiera degli Inventori': "Inventors' Fair",
 'Fomori Vault': 'Fomori Vault',
 'Forgia Mistica': 'Mystic Forge',
 'Forsaken Monument': 'Forsaken Monument',
 'Foundry Inspector': 'Foundry Inspector',
 'Fountainport': 'Fountainport',
 'Galeone dei Conquistadores': "Conqueror's Galleon",
 'Geier Reach Sanitarium': 'Geier Reach Sanitarium',
 'Ginger, Queen of Sweets': 'Ginger, Queen of Sweets',
 'Glaring Fleshraker': 'Glaring Fleshraker',
 'Golem Meteora': 'Meteor Golem',
 'Graffiacarne Furente': 'Glaring Fleshraker',
 'Griglia di Difesa': 'Defense Grid',
 'Hangarback Walker': 'Hangarback Walker',
 'Hedron Archive': 'Hedron Archive',
 'I Dieci Anelli': 'The Ten Rings',
 'Idol of Oblivion': 'Idol of Oblivion',
 'Idolo dell’Oblio': 'Idol of Oblivion',
 'Il Nucleo': 'The Core',
 "Inventors' Fair": "Inventors' Fair",
 'Ispettore della Fonderia': 'Foundry Inspector',
 "Jhoira's Familiar": "Jhoira's Familiar",
 'Karn, Discendente di Urza': 'Karn, Scion of Urza',
 'Karn, Eredità Riforgiata': 'Karn, Legacy Reforged',
 'Karn, Eredità Vivente': 'Karn, Living Legacy',
 'Karn, Legacy Reforged': 'Karn, Legacy Reforged',
 'Karn, Living Legacy': 'Karn, Living Legacy',
 'Karn, Scion of Urza': 'Karn, Scion of Urza',
 "Kozilek's Command": "Kozilek's Command",
 'Kozilek, la Grande Distorsione': 'Kozilek, the Great Distortion',
 'Kozilek, the Great Distortion': 'Kozilek, the Great Distortion',
 'Krang, Signore della Guerra Utrom': 'Krang, Utrom Warlord',
 'Krang, Utrom Warlord': 'Krang, Utrom Warlord',
 'Kuldotha Forgemaster': 'Kuldotha Forgemaster',
 'La Mappa della Fuga': 'Expedition Map',
 'La Triade Capitolina': 'The Capitoline Triad',
 'La Triade della Discordia': 'The Warring Triad',
 'Labirinto di Ugin': "Ugin's Labyrinth",
 'Lamento Distorcente': 'Warping Wail',
 'Liberator, Tottero da Guerra di Urza': "Liberator, Urza's Battlethopter",
 "Liberator, Urza's Battlethopter": "Liberator, Urza's Battlethopter",
 'Lightning Greaves': 'Lightning Greaves',
 'Livellatore Urbano': 'Cityscape Leveler',
 'Manicomio delle Alture Geier': 'Geier Reach Sanitarium',
 'Manifold Key': 'Manifold Key',
 'Mappa della Spedizione': 'Expedition Map',
 'Mastro Forgiatore di Kuldotha': 'Kuldotha Forgemaster',
 'Matzalantli, la Grande Porta': 'Matzalantli, the Great Door',
 'Matzalantli, the Great Door': 'Matzalantli, the Great Door',
 'Memnarch, il Guardiano': 'Memnarch, the Warden',
 'Memnarch, the Warden': 'Memnarch, the Warden',
 'Metalwork Colossus': 'Metalwork Colossus',
 'Meteor Golem': 'Meteor Golem',
 'Millikin': 'Millikin',
 'Mind Stone': 'Mind Stone',
 "Mind's Eye": "Mind's Eye",
 'Miniera di Urza': "Urza's Mine",
 'Monumento Abbandonato': 'Forsaken Monument',
 'Monumento di Eldrazi': 'Eldrazi Monument',
 'Moonsilver Key': 'Moonsilver Key',
 'Myr Battlesphere': 'Myr Battlesphere',
 'Myr Retriever': 'Myr Retriever',
 'Myr da Riporto': 'Myr Retriever',
 'Myr di Palladio': 'Palladium Myr',
 'Mystic Forge': 'Mystic Forge',
 'Non di Questo Mondo': 'Not of This World',
 'Not of This World': 'Not of This World',
 'Null Elemental Blast': 'Null Elemental Blast',
 'Occhio della Mente': "Mind's Eye",
 'Ornithopter of Paradise': 'Ornithopter of Paradise',
 'Ornitottero del Paradiso': 'Ornithopter of Paradise',
 'Orologio a Scarica': 'Unwinding Clock',
 'Paesaggio Devastato': 'Blasted Landscape',
 'Palcoscenico': "Thespian's Stage",
 'Palladium Myr': 'Palladium Myr',
 'Passaggio dei Farabutti': "Rogue's Passage",
 'Phyrexian Triniform': 'Phyrexian Triniform',
 'Piazza degli Eroi': 'Plaza of Heroes',
 'Pietra della Mente': 'Mind Stone',
 'Plaza of Heroes': 'Plaza of Heroes',
 'Reliquary Tower': 'Reliquary Tower',
 'Ricettacolo di Pensieri': 'Thought Vessel',
 'Roccaforte di Darksteel': 'Darksteel Citadel',
 "Rogue's Passage": "Rogue's Passage",
 'Rovine Sepolte': 'Buried Ruin',
 'Sala del Tesoro': 'Treasure Vault',
 'Sala della Collezionista': "Collector's Vault",
 'Sala della Guerra': 'War Room',
 'Sanctum of Ugin': 'Sanctum of Ugin',
 'Santuario degli Dei Rinnegati': 'Shrine of the Forsaken Gods',
 'Santuario di Tirite': 'Tyrite Sanctum',
 'Santuario di Ugin': 'Sanctum of Ugin',
 'Scarica Elementale Nulla': 'Null Elemental Blast',
 'Schinieri dei Fulmini': 'Lightning Greaves',
 'Scrap Trawler': 'Scrap Trawler',
 'Serpe delle Litospire': 'Stonecoil Serpent',
 'Sfera da Battaglia Myr': 'Myr Battlesphere',
 'Shrine of the Forsaken Gods': 'Shrine of the Forsaken Gods',
 'Simulacro Solenne': 'Solemn Simulacrum',
 'Snow-Covered Wastes': 'Snow-Covered Wastes',
 'Sol Ring': 'Sol Ring',
 'Solemn Simulacrum': 'Solemn Simulacrum',
 'Spezia, Regina dei Dolci': 'Ginger, Queen of Sweets',
 'Stivali Piedelesto': 'Swiftfoot Boots',
 'Stonecoil Serpent': 'Stonecoil Serpent',
 'Swiftfoot Boots': 'Swiftfoot Boots',
 'Tempio della Dea Fasulla': 'Temple of the False God',
 'Temple of the False God': 'Temple of the False God',
 'The Capitoline Triad': 'The Capitoline Triad',
 'The Core': 'The Core',
 'The Ten Rings': 'The Ten Rings',
 'The Warring Triad': 'The Warring Triad',
 "Thespian's Stage": "Thespian's Stage",
 'Thopter Assembly': 'Thopter Assembly',
 'Thought Vessel': 'Thought Vessel',
 'Thran Dynamo': 'Thran Dynamo',
 'Threefold Thunderhulk': 'Threefold Thunderhulk',
 'Titano Triplice': 'Triplicate Titan',
 'Torre del Reliquiario': 'Reliquary Tower',
 'Torre di Urza': "Urza's Tower",
 'Tottero Assemblato': 'Thopter Assembly',
 'Treasure Vault': 'Treasure Vault',
 'Triplicate Titan': 'Triplicate Titan',
 'Tuonocolosso Triplice': 'Threefold Thunderhulk',
 'Tutto è Polvere': 'All Is Dust',
 'Tyrite Sanctum': 'Tyrite Sanctum',
 "Ugin's Labyrinth": "Ugin's Labyrinth",
 'Ugin, l’Ineffabile': 'Ugin, the Ineffable',
 'Ugin, the Ineffable': 'Ugin, the Ineffable',
 'Ultima, Origin of Oblivion': 'Ultima, Origin of Oblivion',
 'Ultima, Origine del Caos': 'Ultima, Origin of Oblivion',
 'Unwinding Clock': 'Unwinding Clock',
 "Urza's Cave": "Urza's Cave",
 "Urza's Factory": "Urza's Factory",
 "Urza's Mine": "Urza's Mine",
 "Urza's Power Plant": "Urza's Power Plant",
 "Urza's Tower": "Urza's Tower",
 'War Room': 'War Room',
 'Warping Wail': 'Warping Wail',
 'Wastes': 'Wastes',
 'Zona dell’Esplosione': 'Blast Zone'}
BACK_TO_FRONT = {"Conqueror's Foothold": "Conqueror's Galleon", "The Core": "Matzalantli, the Great Door"}
FRONT_TO_BACK = {v:k for k,v in BACK_TO_FRONT.items()}

def key(value):
    return unicodedata.normalize("NFC", value).replace("’", "'").strip().rstrip("_").casefold()

lookup = {key(k):v for k,v in NAME_MAP.items()}
# Facoltativo: aggiungere traduzioni per nuove carte in nomi_carte.json.
extra = ROOT / "nomi_carte.json"
if extra.is_file():
    lookup.update({key(k):v for k,v in json.loads(extra.read_text(encoding="utf-8-sig")).items()})

# Catalogo Excel: fonte autorevole dei nomi e delle versioni.
try:
    from openpyxl import load_workbook
except ImportError:
    sys.exit("Installa openpyxl: py -m pip install openpyxl")
files = sorted(ROOT.glob("Catalogo_carte_AGG*.xlsx"))
if len(sys.argv) > 1:
    catalog_path = Path(sys.argv[1])
elif len(files) == 1:
    catalog_path = files[0]
else:
    sys.exit("Indica il catalogo Excel come argomento (oppure lascia un solo Catalogo_carte_AGG*.xlsx nella cartella).")
wb = load_workbook(catalog_path, read_only=True, data_only=True)
catalog = [(str(a), str(b or ""), str(e)) for a,b,c,d,e,*_ in list(wb["Catalogo"].values)[1:] if a and c == "Creata"]
wb.close()
by_name = defaultdict(list)
by_flavor = defaultdict(list)
def match_key(v):
    v = key(v)
    v = ''.join(c for c in unicodedata.normalize('NFD', v) if not unicodedata.combining(c))
    return re.sub(r'^(il |la |lo |i |gli |le )', '', v)
for i,(name,flavor,version) in enumerate(catalog):
    by_name[key(name)].append(i)
    if flavor: by_flavor[match_key(flavor)].append(i)
    lookup[key(name)] = name
# Alias storico: il catalogo attuale prevale sul vecchio nome della carta.
ROWS = []
unknown = []
matched = {}
for src in sorted(ROOT.iterdir(), key=lambda p:p.name.casefold()):
    if not src.is_file() or src.suffix.lower() not in {".png", ".jpg", ".jpeg", ".webp"}: continue
    stem = re.sub(r"\s+\(\d+\)$", "", src.stem)
    m = re.fullmatch(r"(.+?)\s+\((.+)\)", stem)
    original, flavor = m.groups() if m else (stem, "")
    name = lookup.get(key(original))
    candidates = by_name.get(key(name or original), [])
    flavors = by_flavor.get(match_key(flavor or original), [])
    both = [i for i in candidates if i in flavors]
    if len(both) == 1: choices = both
    elif len(flavors) == 1 and not candidates: choices = flavors
    elif len(candidates) == 1: choices = candidates
    else: choices = []
    if len(choices) != 1 or choices[0] in matched:
        unknown.append(src.name + " (non riconosciuta, ambigua o duplicata)")
        continue
    matched[choices[0]] = src.name
for i,(name,flavor,version) in enumerate(catalog):
    if i in matched: ROWS.append((matched[i],name,flavor))
catalog_missing = [f"Immagine mancante: {name} ({flavor}) [{version}]" for i,(name,flavor,version) in enumerate(catalog) if i not in matched]

if not ROWS:
    sys.exit("Nessuna immagine riconosciuta nella cartella dello script.")

OUT = ROOT / "Forge_AGG_catalogo"
PIC = OUT / "cache" / "pics" / "cards" / "AGG"
ED = OUT / "data" / "custom" / "editions"
PIC.mkdir(parents=True, exist_ok=True)
ED.mkdir(parents=True, exist_ok=True)
backs = {name:(filename, flavor) for filename,name,flavor in ROWS if name in BACK_TO_FRONT}
counts = Counter(name for _,name,_ in ROWS if name not in BACK_TO_FRONT)
seen = defaultdict(int)
lines = ["[metadata]", "Code=AGG", "Name=The Capitoline Triad", "Date=2026-12-10", "Type=Custom", "", "[cards]"]
missing = list(catalog_missing)
def forge_name(value):
    value = ''.join(c for c in unicodedata.normalize('NFD', value) if not unicodedata.combining(c))
    return ''.join(c for c in value if c not in '\"/:?*<>|')

for filename,name,flavor in ROWS:
    if name in BACK_TO_FRONT:
        targets = {forge_name(name)}
        if flavor:
            targets.add(forge_name(flavor))
    else:
        seen[name] += 1
        display = name if name == "The Mightstone and Weakstone" else (flavor or name)
        targets = {forge_name(display), forge_name(name)}
        if counts[name] > 1:
            targets.add(forge_name(display + str(seen[name])))
        rarity = "L" if name in ("Wastes", "Snow-Covered Wastes") else "S"
        line = f"{len(lines)-6} {rarity} {name}"
        if name in FRONT_TO_BACK:
            back = backs.get(FRONT_TO_BACK[name])
            if back is None:
                missing.append("Retro mancante: " + FRONT_TO_BACK[name])
            if flavor or (back and back[1]):
                flavor = display + " // " + ((back[1] if back else "") or FRONT_TO_BACK[name])
                targets.add(forge_name(flavor))
        if flavor and name != "The Mightstone and Weakstone":
            line += " ${" + json.dumps({"flavorName":flavor},ensure_ascii=False)[1:]
        lines.append(line)
    try:
        with Image.open(ROOT / filename) as im:
            rgba = im.convert("RGBA")
            bg = Image.new("RGB", rgba.size, "white")
            bg.paste(rgba, mask=rgba.getchannel("A"))
            bg = ImageOps.pad(bg, (745, 1040), method=Image.Resampling.LANCZOS, color="white")
            for stem in targets:
                bg.save(PIC / (stem + ".fullborder.jpg"), format="JPEG", quality=85, optimize=True)
    except (OSError, ValueError) as exc:
        missing.append(f"{filename}: {exc}")
(ED / "AGG.txt").write_text("\n".join(lines)+"\n", encoding="utf-8")
(OUT / "file_mancanti.txt").write_text("\n".join(missing), encoding="utf-8")
(OUT / "file_non_riconosciuti.txt").write_text("\n".join(unknown), encoding="utf-8")
print(f"Output: {OUT}; immagini riconosciute: {len(ROWS)}; non riconosciute: {len(unknown)}; problemi: {len(missing)}")

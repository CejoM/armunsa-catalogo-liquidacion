#!/usr/bin/env python3
"""Sincroniza lista productos antigravity.xlsx hacia data/productos.json."""

from datetime import datetime, timezone
from decimal import Decimal, ROUND_HALF_UP
import json
import os
import shutil
import xml.etree.ElementTree as ET
import zipfile

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
XLSX_PATH = os.path.join(ROOT_DIR, "lista-productos-antigravity.xlsx")
if not os.path.exists(XLSX_PATH):
    XLSX_PATH = os.path.join(ROOT_DIR, "lista productos antigravity.xlsx")
IMG_DIR = os.path.join(ROOT_DIR, "assets", "img")
OUT_JSON = os.path.join(ROOT_DIR, "data", "productos.json")
MIN_DIR = os.path.join(ROOT_DIR, "Catalogo-Minorista")
MIN_IMG_DIR = os.path.join(MIN_DIR, "assets", "img")
MIN_OUT_JSON = os.path.join(MIN_DIR, "data", "productos.json")

COMPANY = "Inversiones Armunsa E.I.R.L."
WA_NUMBER = "51948206358"
WA_DISPLAY = "948 206 358"

HERO_PRIORITY = {
    "Cuaderno de apuntes": ["cuaderno2", "cuaderno1"],
    "Taza colores": ["taza1", "taza2", "taza3"],
    "Calculadora": ["calculadora1", "calculadora2"],
    "Audifono Ewtto": ["audifono1", "audifono2", "audifono3"],
    "Tijera pequeña": ["tijera1", "tijera2"],
    "Gafas protectoras": ["gafas2", "gafas1"],
    "Set de Vasos Pisqueros": ["vasos2", "vasos1"],
    "Set de 2 Tijeras": ["2tijeras3", "2tijeras1", "2tijeras2"],
    "Frutero de plastico": ["frutero1", "frutero3", "frutero2"],
    "Linterna LED para Cabeza": ["linterna1", "linterna2"],
    "Cuchillo Panero 30 cm": ["cpanero2", "cpanero1"],
    "Set de 6 Destornilladores": ["destornilladores1"],
    "Set Cuter + Tijera": ["cutertijera3", "cutertijera1", "cutertijera2"],
    "Comedero de Perros": ["comedero2", "comedero1"],
    'Cuchillo de Cocina 7"': ["ccocina1"],
    'Cuchillo pescador 7"': ["cpescador1", "cpescador2"],
    "Pelador de Papa Facusa": ["pelador2", "pelador3", "pelador1"],
    "Set de 3 Tijeras": ["3tijeras2", "3tijeras1"],
    "Set de 3 Peines": ["3peines1", "3peines2"],
    "Taza Navideña": ["navidena-1", "navidena-3", "navidena-2", "navidena-4"],
    "Taza Navideña con Cucharita": ["navidena-con-cucharita-2", "navidena-con-cucharita-1"],
    "Tomatodo": ["tomatodo2", "tomatodo1", "tomatodo3"],
}


def to_number(val, default=0.0):
    if val is None or str(val).strip() == "":
        return default
    try:
        return float(val)
    except (ValueError, TypeError):
        return default


def parse_positive_float(val):
    num = to_number(val, 0.0)
    return num if num > 0 else None


def load_excel_products(xlsx_path: str):
    ns = {"a": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    with zipfile.ZipFile(xlsx_path) as z:
        shared = []
        if "xl/sharedStrings.xml" in z.namelist():
            sroot = ET.fromstring(z.read("xl/sharedStrings.xml"))
            shared = [
                "".join(t.text or "" for t in si.findall(".//a:t", ns))
                for si in sroot.findall("a:si", ns)
            ]
        sheet_root = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
        rows = []
        for row in sheet_root.findall(".//a:row", ns):
            cells = {}
            for c in row.findall("a:c", ns):
                ref = c.attrib.get("r", "")
                col = "".join(ch for ch in ref if ch.isalpha())
                t = c.attrib.get("t")
                v = c.find("a:v", ns)
                if v is None:
                    is_el = c.find("a:is", ns)
                    val = (
                        "".join(x.text or "" for x in is_el.findall(".//a:t", ns))
                        if is_el is not None
                        else None
                    )
                elif t == "s":
                    val = shared[int(v.text)]
                else:
                    val = v.text
                cells[col] = val
            rows.append(cells)

    if not rows:
        raise RuntimeError("No se encontraron filas en la hoja principal del Excel.")

    header = rows[0]
    col_map = {}
    for col_letter, title in header.items():
        if not title:
            continue
        t_low = title.strip().lower()
        if t_low == "producto":
            col_map["name"] = col_letter
        elif "docena" in t_low:
            col_map["dozen"] = col_letter
        elif "unidades" in t_low and "caja" in t_low:
            col_map["box_units"] = col_letter
        elif "unidad" in t_low and "caja" in t_low:
            col_map["box_unit_price"] = col_letter
        elif "caja" in t_low:
            col_map["box_total"] = col_letter
        elif "archivo" in t_low:
            col_map["files"] = col_letter
        elif t_low == "inicial":
            col_map["inicial"] = col_letter
        elif t_low == "compras":
            col_map["compras"] = col_letter
        elif t_low == "ventas":
            col_map["ventas"] = col_letter
        elif t_low == "disponible":
            col_map["disponible"] = col_letter
        elif "porcentaje" in t_low:
            col_map["porcentaje"] = col_letter
        elif "minorista" in t_low:
            col_map["minorista"] = col_letter

    available_imgs = {
        os.path.splitext(f)[0].lower(): f"assets/img/{f}"
        for f in sorted(os.listdir(IMG_DIR))
        if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))
    }

    products = []
    for idx, r in enumerate(rows[1:], start=1):
        name = (r.get(col_map["name"]) or "").strip()
        if not name:
            continue

        price_dozen = round(to_number(r.get(col_map["dozen"]), 0.0), 4)
        raw_box_total = parse_positive_float(r.get(col_map.get("box_total", "")))
        raw_box_unit = parse_positive_float(r.get(col_map.get("box_unit_price", "")))
        if "box_units" in col_map:
            raw_box_units = r.get(col_map["box_units"])
            parsed_box_units = int(round(to_number(raw_box_units, 0.0)))
        else:
            parsed_box_units = 48

        inicial = int(round(to_number(r.get(col_map.get("inicial", "")), 0.0)))
        compras = int(round(to_number(r.get(col_map.get("compras", "")), 0.0)))
        ventas = int(round(to_number(r.get(col_map.get("ventas", "")), 0.0)))

        # Formula obligatoria: Disponible = Inicial + Compras - Ventas
        if "inicial" in col_map and "compras" in col_map and "ventas" in col_map:
            disponible = max(0, inicial + compras - ventas)
        else:
            disponible = max(0, int(round(to_number(r.get(col_map.get("disponible", "")), 0.0))))

        raw_files = [
            x.strip().lower()
            for x in (r.get(col_map["files"]) or "").split(",")
            if x.strip()
        ]
        preferred = HERO_PRIORITY.get(name, [])
        ordered_keys = [k for k in preferred if k in raw_files] + [
            k for k in raw_files if k not in preferred
        ]

        photo_paths = []
        for k in ordered_keys:
            rel_path = available_imgs.get(k)
            if not rel_path:
                raise FileNotFoundError(
                    f"No se encontró imagen '{k}' en {IMG_DIR} para el producto '{name}'"
                )
            photo_paths.append(rel_path)

        if parsed_box_units > 0 and (raw_box_total is not None or raw_box_unit is not None):
            box_units = parsed_box_units
            if "box_unit_price" in col_map and raw_box_total is not None:
                box_total = round(raw_box_total, 2)
                price_box = raw_box_total / box_units
            elif raw_box_total is not None:
                if price_dozen > 0 and raw_box_total > price_dozen and (raw_box_total / box_units) <= (price_dozen * 1.05):
                    box_total = round(raw_box_total, 2)
                    price_box = raw_box_total / box_units
                else:
                    price_box = raw_box_total
                    box_total = round(raw_box_total * box_units, 2)
            else:
                price_box = raw_box_unit
                box_total = round(raw_box_unit * box_units, 2)
            raw_savings = round((1.0 - (price_box / price_dozen)) * 100) if price_dozen > 0 else 0
            savings_pct = raw_savings if raw_savings > 0 else None
        else:
            price_box = None
            box_units = None
            box_total = None
            savings_pct = None

        # Formula obligatoria minorista: REDONDEAR(PrecioDocena * (1 + Porcentaje), 1) -> segundo decimal siempre en 0
        if "porcentaje" in col_map:
            porcentaje = to_number(r.get(col_map["porcentaje"]), 0.25)
            p_dec = Decimal(str(round(price_dozen, 4)))
            pct_dec = Decimal(str(round(porcentaje, 6)))
            price_unit = float((p_dec * (Decimal("1") + pct_dec)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))
        elif "minorista" in col_map and r.get(col_map["minorista"]) not in (None, ""):
            porcentaje = 0.25
            price_unit = float(Decimal(str(round(to_number(r.get(col_map["minorista"]), 0.0), 4))).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))
        else:
            porcentaje = 0.25
            p_dec = Decimal(str(round(price_dozen, 4)))
            price_unit = float((p_dec * Decimal("1.25")).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))

        products.append(
            {
                "id": idx,
                "order": idx,
                "num": f"{idx:02d}",
                "name": name,
                "priceDozen": round(price_dozen, 2),
                "dozenTotal": round(price_dozen * 12, 2),
                "priceBox": round(price_box, 2) if price_box is not None else None,
                "boxUnits": box_units,
                "boxTotal": box_total,
                "savingsPct": savings_pct,
                "porcentaje": round(porcentaje, 4),
                "priceUnit": price_unit,
                "inicial": inicial,
                "compras": compras,
                "ventas": ventas,
                "disponible": disponible,
                "photos": photo_paths,
            }
        )

    return products


def main():
    products = load_excel_products(XLSX_PATH)
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    # 1. Salida mayorista (estructura preservada intacta)
    wholesale_products = [
        {k: v for k, v in p.items() if k not in ("porcentaje", "priceUnit")}
        for p in products
    ]
    payload = {
        "updatedAt": now_iso,
        "company": COMPANY,
        "whatsapp": WA_NUMBER,
        "whatsappDisplay": WA_DISPLAY,
        "minPurchase": "1 docena",
        "validity": "Hasta agotar stock",
        "products": wholesale_products,
    }
    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    print(f"SYNC_OK (Mayorista): {len(wholesale_products)} productos -> {OUT_JSON}")

    # 2. Salida minorista (Catalogo-Minorista/data/productos.json)
    os.makedirs(MIN_IMG_DIR, exist_ok=True)
    for fname in os.listdir(IMG_DIR):
        if fname.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
            src_f = os.path.join(IMG_DIR, fname)
            dst_f = os.path.join(MIN_IMG_DIR, fname)
            if not os.path.exists(dst_f):
                shutil.copy2(src_f, dst_f)

    retail_products = [
        {
            "id": p["id"],
            "order": p["order"],
            "num": p["num"],
            "name": p["name"],
            "priceUnit": p["priceUnit"],
            "porcentaje": p["porcentaje"],
            "disponible": p["disponible"],
            "photos": p["photos"],
        }
        for p in products
    ]
    retail_payload = {
        "updatedAt": now_iso,
        "company": COMPANY,
        "whatsapp": WA_NUMBER,
        "whatsappDisplay": WA_DISPLAY,
        "minPurchase": "1 unidad",
        "validity": "Hasta agotar stock",
        "products": retail_products,
    }
    os.makedirs(os.path.dirname(MIN_OUT_JSON), exist_ok=True)
    with open(MIN_OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(retail_payload, f, ensure_ascii=False, indent=2)
    print(f"SYNC_OK (Minorista): {len(retail_products)} productos -> {MIN_OUT_JSON}")


if __name__ == "__main__":
    main()

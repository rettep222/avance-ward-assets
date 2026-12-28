#!/usr/bin/env python3
"""Read-only inventory of GLB assets in this repository. Does not modify source models."""
import json
import struct
from pathlib import Path

ROOT = Path(".")
OUT = ROOT / "catalogo"
OUT.mkdir(exist_ok=True)

def read_glb(path):
    with path.open("rb") as f:
        header = f.read(12)
        if len(header) != 12:
            raise ValueError("Cabecera incompleta")
        magic, version, total_length = struct.unpack("<4sII", header)
        if magic != b"glTF":
            raise ValueError("No tiene firma GLB")
        if version != 2:
            raise ValueError(f"Versión GLB no compatible: {version}")
        chunk_header = f.read(8)
        if len(chunk_header) != 8:
            raise ValueError("No se encontró el bloque JSON")
        chunk_length, chunk_type = struct.unpack("<II", chunk_header)
        if chunk_type != 0x4E4F534A:
            raise ValueError("El primer bloque no es JSON")
        raw = f.read(chunk_length)
        doc = json.loads(raw.decode("utf-8").rstrip("\x00 \t\r\n"))
    nodes = doc.get("nodes", [])
    meshes = doc.get("meshes", [])
    materials = doc.get("materials", [])
    skins = doc.get("skins", [])
    animations = doc.get("animations", [])
    scenes = doc.get("scenes", [])
    images = doc.get("images", [])
    node_names = [n.get("name", "") for n in nodes if n.get("name")]
    mesh_names = [m.get("name", "") for m in meshes if m.get("name")]
    anim_names = [a.get("name", "") for a in animations if a.get("name")]
    text = " ".join([path.name] + node_names + mesh_names).lower()
    if any(k in text for k in ("car", "vehicle", "sedan", "truck", "auto", "sports")):
        category = "vehiculo_posible"
    elif any(k in text for k in ("motorcycle", "motorbike", "bike", "moto")):
        category = "moto_posible"
    elif any(k in text for k in ("lamp", "streetlight", "street_light", "lantern", "lightpole", "farol")):
        category = "objeto_escenario_posible"
    elif any(k in text for k in ("robot", "hound", "enemy", "soldier", "guard", "cyborg", "character", "hero", "human")):
        category = "personaje_o_enemigo_posible"
    else:
        category = "sin_clasificar"
    return {
        "archivo": str(path).replace("\\", "/"),
        "bytes": path.stat().st_size,
        "mb": round(path.stat().st_size / (1024 * 1024), 2),
        "glb_version": version,
        "longitud_declarada_bytes": total_length,
        "escenas": len(scenes),
        "nodos": len(nodes),
        "mallas": len(meshes),
        "materiales": len(materials),
        "texturas_imagen": len(images),
        "esqueletos_skins": len(skins),
        "animaciones": len(animations),
        "nombres_animaciones": anim_names,
        "nombres_nodos_muestra": node_names[:80],
        "nombres_mallas": mesh_names[:80],
        "categoria_sugerida_por_nombre": category,
        "nota": "La categoría es una sugerencia automática por nombres; confirmar visualmente antes de integrar."
    }

records = []
errors = []
for path in sorted(ROOT.rglob("*.glb")):
    if ".git" in path.parts:
        continue
    try:
        records.append(read_glb(path))
    except Exception as exc:
        errors.append({"archivo": str(path).replace("\\", "/"), "error": str(exc)})

catalog = {
    "repositorio": "rettep222/avance-ward-assets",
    "tipo": "inventario_estatico_glb",
    "cantidad_modelos_leidos": len(records),
    "cantidad_errores": len(errors),
    "modelos": records,
    "errores": errors,
}
(OUT / "modelos_3d.json").write_text(json.dumps(catalog, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

lines = [
    "# Inventario automático de modelos GLB",
    "",
    f"Modelos leídos correctamente: **{len(records)}**",
    f"Errores de lectura: **{len(errors)}**",
    "",
    "> Este informe inspecciona la cabecera y el bloque JSON de GLB 2.0. No renderiza modelos ni valida calidad visual, rigging, física o compatibilidad final con Godot.",
    "",
    "| Archivo | MB | Nodos | Mallas | Materiales | Skins | Animaciones | Categoría sugerida |",
    "|---|---:|---:|---:|---:|---:|---:|---|",
]
for r in records:
    lines.append("| {} | {} | {} | {} | {} | {} | {} | {} |".format(
        r["archivo"], r["mb"], r["nodos"], r["mallas"], r["materiales"],
        r["esqueletos_skins"], r["animaciones"], r["categoria_sugerida_por_nombre"]))
if errors:
    lines += ["", "## Errores"] + ["- {}: {}".format(e["archivo"], e["error"]) for e in errors]
(OUT / "INVENTARIO.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("GLB leídos: {}; errores: {}".format(len(records), len(errors)))

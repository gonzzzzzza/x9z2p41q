"""Guía XMLTV de 40mediagroup. Crea epg40.xml.gz (se ejecuta en GitHub Actions)."""
import gzip
import json
import sys
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone

BASE = "https://api.40mediagroup.com/xmltv/programacion/{}/guia.json"
ARG = timezone(timedelta(hours=-3))

CANALES = [
    ('40media-ENTFamily', 'ENT Family',
     'https://www.40mediagroup.com/channels/sm/ent-family.webp',
     'Para ver con los chicos sin tener que cuidar el control.', 'entfamily'),
    ('40media-ENTChannel', 'ENT Channel',
     'https://www.40mediagroup.com/channels/sm/ent-channel.webp',
     'Películas y series que marcaron generaciones, las 24 horas.', 'entchannel'),
    ('40media-ENTExtreme', 'ENT Extreme',
     'https://www.40mediagroup.com/images/channels/ent-extreme.png',
     'Acción, aventura y adrenalina sin pausa.', 'entextreme'),
    ('40media-ENTComedy', 'ENT Comedy',
     'https://www.40mediagroup.com/images/channels/ent-comedy.png',
     'Veinticuatro horas pensadas para reírse.', 'entcomedy'),
    ('40media-ENTMovies', 'ENT Movies',
     'https://www.40mediagroup.com/images/channels/ent-movies.png',
     'Cine todo el día: taquilla, sagas y noches de pochoclo.', 'entmovies'),
    ('40media-ENTDrama', 'ENT Drama',
     'https://www.40mediagroup.com/images/channels/ent-drama.png',
     'Historias intensas que se quedan hasta el final.', 'entdrama'),
    ('40media-ENTClassic', 'ENT Classic',
     'https://www.40mediagroup.com/images/channels/ent-classic.png',
     'Los clásicos que siempre vuelven a la pantalla.', 'entclassic'),
    ('40media-ENTLife', 'ENT Life',
     'https://www.40mediagroup.com/images/channels/ent-life.png',
     'Películas basadas en historias de la vida real.', 'entlife'),
    ('40media-cuarentaTV', 'cuarentaTV',
     'https://www.40mediagroup.com/channels/cuarentatv.webp',
     'Por amor al arte.', 'cuarentatv'),
    ('40media-Totalmusic', 'Totalmusic',
     'https://www.40mediagroup.com/channels/sm/totalmusic.webp',
     'Videoclips de todos los géneros, las 24 horas.', 'totalmusic'),
    ('40media-Totalmusic00s', 'Totalmusic 00s',
     'https://www.40mediagroup.com/channels/sm/totalmusic-00s.webp',
     'Los grandes éxitos del nuevo milenio.', 'totalmusic-00s'),
    ('40media-Totalmusic80s', 'Totalmusic 80s',
     'https://www.40mediagroup.com/channels/sm/totalmusic-80s.webp',
     'Éxitos y joyas de la década dorada.', 'totalmusic-80s'),
]


def descargar(carpeta):
    req = urllib.request.Request(BASE.format(carpeta), headers={
        "User-Agent": "EPG-Gonza/1.0 (+https://gonza.alwaysdata.net)",
        "Accept": "application/json",
    })
    with urllib.request.urlopen(req, timeout=30) as r:
        datos = r.read()
    if datos[:2] == b"\x1f\x8b":
        datos = gzip.decompress(datos)
    return json.loads(datos.decode("utf-8-sig"))["programmes"]


def hora(texto):
    return datetime.fromisoformat(texto.replace("Z", "+00:00")).astimezone(ARG).strftime("%Y%m%d%H%M%S %z")


def main():
    tv = ET.Element("tv", {"generator-info-name": "40mediagroup-github"})
    for cid, nombre, logo, _, _ in CANALES:
        c = ET.SubElement(tv, "channel", id=cid)
        ET.SubElement(c, "display-name").text = nombre
        ET.SubElement(c, "icon", src=logo)

    total, errores = 0, []
    for cid, _, _, defecto, carpeta in CANALES:
        try:
            for item in descargar(carpeta):
                p = ET.SubElement(tv, "programme", channel=cid,
                                  start=hora(item["start"]), stop=hora(item["stop"]))
                ET.SubElement(p, "title").text = item.get("title") or "Sin título"
                if item.get("subtitle"):
                    ET.SubElement(p, "sub-title").text = item["subtitle"]
                ET.SubElement(p, "desc").text = item.get("desc") or defecto
                if item.get("category"):
                    ET.SubElement(p, "category").text = item["category"]
                if item.get("icon"):
                    ET.SubElement(p, "icon", src=item["icon"])
                total += 1
        except Exception as e:
            errores.append(f"{cid}: {e}")

    print(f"programas: {total}")
    for e in errores:
        print("ERROR", e)

    if errores or total == 0:
        sys.exit(1)

    ET.indent(tv)
    xml = ET.tostring(tv, encoding="utf-8", xml_declaration=True)
    with open("epg40.xml.gz", "wb") as f:
        f.write(gzip.compress(xml, 9, mtime=0))
    print("Creado epg40.xml.gz")


if __name__ == "__main__":
    main()

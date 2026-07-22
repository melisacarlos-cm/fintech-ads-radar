#!/usr/bin/env python3
"""
Actualizador diario del dashboard Fintech Ads Radar (competidores de PayJoy · México).

Uso:
  1. El agente diario recolecta los números del día y escribe ./today.json:
     {
       "date": "2026-07-23",
       "followers": { "@handle": 123456, ... },                      # seguidores IG de hoy
       "ads":       { "@handle": {"active": 31, "week": 8}, ... },    # opcional (Meta Ad Library)
       "visits":    { "@handle": 1750000, ... },                     # opcional (Similarweb/Semrush)
       "fb":        { "@handle": 552000, ... }                       # opcional (seguidores FB)
     }
     Los handles son los mismos del bloque BRANDS (p. ej. "@nu.mx", "@payjoy_mx").
  2. Corre:  python3 update.py
  3. Esto muta index.html en el lugar:
     - agrega {d:"date",v:N} al followersHist de cada marca (activa el % de crecimiento real)
     - actualiza ads.active / ads.week, visits y fb de las marcas con datos nuevos
     - actualiza SNAPSHOT_DATE y NOW
  4. Luego el agente publica el HTML (git push → GitHub Pages) al mismo link.

Regla de honestidad: si un dato no se encontró hoy, NO lo incluyas en today.json.
El script solo actualiza las marcas presentes; las ausentes conservan su último valor.
"""
import json, re, sys, os

HTML = os.path.join(os.path.dirname(__file__), "index.html")
TODAY = os.path.join(os.path.dirname(__file__), "today.json")

def now_decimal(date_str):
    y, m, d = (int(x) for x in date_str.split("-"))
    return y + ((m - 1) * 30 + (d - 1)) / 365.0

def set_scalar(html, handle, field, value):
    """Reemplaza `field:<num|null>` dentro del objeto de la marca dada."""
    pat = re.compile(r'(handle:"' + re.escape(handle) + r'"[\s\S]*?\b' + field + r':)(?:\d+|null)')
    m = pat.search(html)
    if not m:
        print(f"  ! no encontré {field} para {handle}")
        return html, False
    return html[:m.start()] + m.group(1) + str(int(value)) + html[m.end():], True

def main():
    if not os.path.exists(TODAY):
        sys.exit("No existe today.json — el agente debe crearlo primero.")
    data = json.load(open(TODAY))
    date = data["date"]
    followers = data.get("followers", {})
    ads = data.get("ads", {})
    visits = data.get("visits", {})
    fb = data.get("fb", {})

    html = open(HTML, encoding="utf-8").read()
    orig = html
    added, adupd, vupd, fbupd = [], [], [], []

    # 1) append snapshot a followersHist por handle
    for handle, val in followers.items():
        val = int(val)
        pat = re.compile(r'(handle:"' + re.escape(handle) + r'"[\s\S]*?followersHist:\[)([\s\S]*?)(\])')
        m = pat.search(html)
        if not m:
            print(f"  ! no encontré followersHist para {handle}")
            continue
        if f'd:"{date}"' in m.group(2):
            print(f"  = {handle} ya tiene snapshot de {date}, salto")
            continue
        # si el último valor es null (marca sin dato inicial), lo reemplazamos en vez de anexar
        inner = m.group(2)
        if re.search(r'v:null\s*\}\s*$', inner.strip()):
            inner = re.sub(r'\{d:"[^"]*",v:null\}', f'{{d:"{date}",v:{val}}}', inner)
            new = m.group(1) + inner + m.group(3)
        else:
            new = m.group(1) + inner + f',{{d:"{date}",v:{val}}}' + m.group(3)
        html = html[:m.start()] + new + html[m.end():]
        added.append(handle)

    # 2) actualiza ads.active / ads.week por handle
    for handle, a in ads.items():
        act = a.get("active"); wk = a.get("week")
        if act is None:
            continue
        pat = re.compile(r'(handle:"' + re.escape(handle) + r'"[\s\S]*?ads:\{active:)(?:\d+|null)(,week:)(?:\d+|null)')
        m = pat.search(html)
        if not m:
            print(f"  ! no encontré ads para {handle}")
            continue
        wk_s = str(int(wk)) if wk is not None else "null"
        new = m.group(1) + str(int(act)) + m.group(2) + wk_s
        html = html[:m.start()] + new + html[m.end():]
        adupd.append(handle)

    # 3) actualiza visits y fb (escalares)
    for handle, val in visits.items():
        if val is None:
            continue
        html, ok = set_scalar(html, handle, "visits", val)
        if ok:
            vupd.append(handle)
    for handle, val in fb.items():
        if val is None:
            continue
        html, ok = set_scalar(html, handle, "fb", val)
        if ok:
            fbupd.append(handle)

    # 4) fecha y NOW
    html = re.sub(r'const SNAPSHOT_DATE = "[^"]*";', f'const SNAPSHOT_DATE = "{date}";', html)
    html = re.sub(r'const NOW = [^;]+;', f'const NOW = {now_decimal(date):.5f};', html)

    if html == orig:
        print("Sin cambios.")
        return
    open(HTML, "w", encoding="utf-8").write(html)
    print(f"OK {date}: seguidores [{', '.join(added) or 'ninguno'}]; "
          f"ads [{', '.join(adupd) or 'ninguno'}]; "
          f"visitas [{', '.join(vupd) or 'ninguno'}]; "
          f"fb [{', '.join(fbupd) or 'ninguno'}]")

if __name__ == "__main__":
    main()

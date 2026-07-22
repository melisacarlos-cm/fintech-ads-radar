# Fintech Ads Radar 💳

Dashboard de benchmark competitivo de las principales **fintechs de financiamiento en México** — los competidores de PayJoy.
Rastrea presencia en Instagram/Facebook, tráfico web, descargas de app y actividad publicitaria en Meta.

**Repo con el código y la automatización.** El dashboard se comparte por su link público (GitHub Pages).

## Marcas
Nubank · Ualá · Stori · Kueski · Aplazo · **PayJoy** (referencia propia, marcada con ★ / TÚ)

## Archivos
- `index.html` — el dashboard (datos embebidos en el bloque `const BRANDS` / `CAMPAIGNS` / `FLIGHT_SAMPLE`).
- `update.py` — actualizador diario: lee `today.json` y muta el HTML (snapshot de seguidores, ads, visitas, FB, fecha).
- `today.json` — (lo escribe el agente diario) números recolectados del día.

## Flujo del tracking diario
1. Recolectar por marca: seguidores IG (agregadores/perfil), seguidores FB, visitas web (Similarweb/Semrush),
   ads activos (Meta Ad Library, México) y descargas de app (AppBrain/Sensor Tower).
2. Escribir `today.json`:
   ```json
   { "date":"2026-07-23",
     "followers": {"@nu.mx":253000, "@stori.card":96000, "@uala_mex":26000,
                   "@kueskipay":63000, "@aplazomexico":56000, "@payjoy_mx":15000},
     "visits":    {"@nu.mx":1750000, "@kueskipay":4900000, "@payjoy_mx":867000},
     "ads":       {"@nu.mx":{"active":31,"week":8}},
     "fb":        {"@stori.card":166000} }
   ```
3. `python3 update.py` → muta `index.html`.
4. Publicar: `git add -A && git commit && git push` → GitHub Pages actualiza el link.

## Fuentes y honestidad
- Seguidores IG/FB, posts: perfiles públicos y agregadores (StarNgage, SpeakRJ, SocialBlade).
- Visitas web: Similarweb / Semrush (estimado). Ojo: `nu.com.mx` y `uala.mx` son dominios de marketing
  (subestiman su escala real in-app); `payjoy.com` y `kueski.com` son dominios globales (tráfico inflado vs. MX-only).
- Descargas de app: AppBrain / Sensor Tower.
- Ads: Meta Ad Library (México). El conteo exacto es JS-renderizado → hasta capturarlo, "s/d".
- Campañas, rondas y movimientos: prensa del sector (Expansión, El Universal, PRNewswire, BusinessWire, LatamFintech, RoastBrief, Merca2.0).
- **Regla de oro:** si un dato no se encuentra, NO se inventa — se deja "—" / "s/d" o se conserva el último valor.

"""Arma /gotera/index.html a partir de _fuente/gotera.html.

La cabeza de medición se copia de google-ads/index.html, para que los
identificadores de Google estén en un solo lugar. Uso:  python3 _fuente/build_gotera.py
"""
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
lp = (RAIZ / "google-ads/index.html").read_text(encoding="utf-8")
html = (RAIZ / "_fuente/gotera.html").read_text(encoding="utf-8")

gtm = re.search(r"<!-- Google Tag Manager -->\s*<script>(.*?)</script>\s*<!-- End Google Tag Manager -->", lp, re.S).group(1).strip()
ids = {k: re.search(k + r":\s*'([^']+)'", lp).group(1) for k in ("ADS_ID", "ADS_LABEL_WA", "GA4_ID")}

URL = "https://cifragrowth.com/gotera/"
TIT = "La Gotera: encontrá dónde se te van las consultas | Cifra Growth"
DES = "Ocho preguntas para dueños de empresas de servicios. Mirá en qué paso se pierden tus consultas y llevate un mensaje listo para arreglarlo. Sin mail ni registro."
CORTO = "Antes de pagar más publicidad, encontrá tu gotera"

# Antes de cargar Google se limpia la dirección: queda solo el origen de la visita (utm y clic de anuncio).
# El nombre de #para= se lee en el navegador y queda en el historial de esa pestaña, no en la dirección.
# Si algo de esto falla, CIFRA_MEDIR queda en false y no se carga ninguna etiqueta de Google.
LIMPIEZA = """<script>
window.CIFRA_WEB = true; window.CIFRA_MEDIR = false; window.CIFRA_PARA = '';
(function(){
  var SI = /^(utm_(source|medium|campaign|content|term|id)|gclid|gbraid|wbraid|gad_source|gad_campaignid|fbclid)$/, D = document;
  function limpiar(){
    var u = new URL(location.href), q = new URLSearchParams(), nombre = '';
    try { nombre = new URLSearchParams(u.hash.slice(1)).get('para') || (history.state && history.state.para) || ''; } catch (e) {}
    u.searchParams.forEach(function(v, k){ if (SI.test(k) && !/@|%40/.test(v) && !q.has(k)) q.set(k, v); });
    var limpia = u.origin + u.pathname + (q.toString() ? '?' + q : '');
    history.replaceState(nombre ? { para: nombre } : null, '', limpia);
    window.CIFRA_PARA = nombre;
    return limpia;
  }
  try {
    var limpia = limpiar(), ref = '';
    if (D.referrer) { var o = new URL(D.referrer); ref = o.origin + (o.origin === location.origin ? o.pathname : '/'); }
    Object.defineProperty(D, 'referrer', { configurable: true, get: function(){ return ref; } });
    window.CIFRA_PAGINA = { page_location: limpia, page_referrer: ref };
    window.CIFRA_MEDIR = location.href === limpia && D.referrer === ref;
    // si pegan un link personalizado con el juego ya abierto, se limpia antes de que Google lo vea
    addEventListener('popstate', function(e){ if (location.hash) { e.stopImmediatePropagation(); limpiar(); location.reload(); } }, true);
  } catch (e) {}
})();
</script>"""

cabeza = f"""{LIMPIEZA}
<script>
window.CIFRA_TRACKING = {{ ADS_ID: '{ids["ADS_ID"]}', ADS_LABEL_WA: '{ids["ADS_LABEL_WA"]}', GA4_ID: '{ids["GA4_ID"]}' }};
if (window.CIFRA_MEDIR) {{
  {gtm}
  window.gtag = function(){{ dataLayer.push(arguments); }};
  gtag('set', window.CIFRA_PAGINA);
  gtag('js', new Date());
  gtag('config', window.CIFRA_TRACKING.ADS_ID);
  gtag('config', window.CIFRA_TRACKING.GA4_ID);
}}
</script>
<meta name="description" content="{DES}">
<link rel="canonical" href="{URL}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Cifra Growth">
<meta property="og:locale" content="es_AR">
<meta property="og:url" content="{URL}">
<meta property="og:title" content="{CORTO}">
<meta property="og:description" content="{DES}">
<meta property="og:image" content="{URL}og-gotera.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:alt" content="Punto, el plomero de Cifra, junto a una cañería que pierde agua">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/icon-32.png" sizes="32x32">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">"""

html = re.sub(r'<meta name="claude:search"[^>]*>\n', "", html)
html = re.sub(r"<title>.*?</title>", f"<title>{TIT}</title>", html)
html = re.sub(r"window\.__g=.*\n", "", html)
html = html.replace("<!--CABEZA-->", cabeza)
assert "<!--CABEZA-->" not in html and html.count("GTM-") == 1 and "ns.html" not in html

(RAIZ / "gotera").mkdir(exist_ok=True)
(RAIZ / "gotera/index.html").write_text(html, encoding="utf-8")
print("gotera/index.html", len(html))

"""Arma /gotera/index.html a partir de _fuente/gotera.html.

La cabeza de medición se copia de google-ads/index.html, para que los
identificadores de Google estén en un solo lugar. Uso:  python3 _fuente/build_gotera.py
"""
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
lp = (RAIZ / "google-ads/index.html").read_text(encoding="utf-8")
html = (RAIZ / "_fuente/gotera.html").read_text(encoding="utf-8")

gtm = re.search(r"<!-- Google Tag Manager -->.*?<!-- End Google Tag Manager -->", lp, re.S).group(0)
ids = {k: re.search(k + r":\s*'([^']+)'", lp).group(1) for k in ("ADS_ID", "ADS_LABEL_WA", "GA4_ID")}
noscript = re.search(r"<!-- Google Tag Manager \(noscript\) -->.*?<!-- End Google Tag Manager \(noscript\) -->", lp, re.S).group(0)

URL = "https://cifragrowth.com/gotera/"
TIT = "La Gotera: encontrá dónde se te van las consultas | Cifra Growth"
DES = "Ocho preguntas para dueños de empresas de servicios. Mirá en qué paso se pierden tus consultas y llevate un mensaje listo para arreglarlo. Sin mail ni registro."
CORTO = "Antes de pagar más publicidad, encontrá tu gotera"

# El nombre de ?para= se saca de la dirección antes de cargar Google, para que no llegue a Analytics.
PARA = """<script>
(function(){try{
  var u = new URL(location.href), p = u.searchParams.get('para');
  if (p){ sessionStorage.setItem('gotera_para', p); u.searchParams.delete('para'); history.replaceState(null, '', u.pathname + u.search + u.hash); }
  window.CIFRA_PARA = p || sessionStorage.getItem('gotera_para') || '';
}catch(e){}})();
</script>"""

cabeza = f"""{PARA}
{gtm}
<script>
window.CIFRA_TRACKING = {{ ADS_ID: '{ids["ADS_ID"]}', ADS_LABEL_WA: '{ids["ADS_LABEL_WA"]}', GA4_ID: '{ids["GA4_ID"]}' }};
window.dataLayer = window.dataLayer || [];
function gtag(){{dataLayer.push(arguments);}}
gtag('js', new Date());
gtag('config', window.CIFRA_TRACKING.ADS_ID);
gtag('config', window.CIFRA_TRACKING.GA4_ID);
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
html = html.replace("<!--CABEZA-->", cabeza).replace("<body>\n", f"<body>\n{noscript}\n", 1)
assert "<!--CABEZA-->" not in html and html.count("GTM-") == 2

(RAIZ / "gotera").mkdir(exist_ok=True)
(RAIZ / "gotera/index.html").write_text(html, encoding="utf-8")
print("gotera/index.html", len(html))

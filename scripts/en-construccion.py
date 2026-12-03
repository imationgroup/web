#!/usr/bin/env python3
"""Pone la web en «web en construcción».

Cambia el <body> de la portada, Servicios y Proyectos de cada idioma por un
aviso de web en construcción, con el contacto. El <head> se queda tal cual
(título, canonical, hreflang, JSON-LD), así el SEO y el smoke test no se
rompen. Privacidad, términos y la 404 no se tocan: los textos legales tienen
que seguir accesibles.

Uso (desde la raíz del repo):
    python scripts/en-construccion.py

Para volver a la web de verdad: revertir el commit que hizo el cambio
(`git revert <commit>`), que deja las páginas como estaban.
"""

import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PAGINAS = ["index.html", "services.html", "projects.html"]

TEXTOS = {
    "es": ("Web en construcción", "Estamos preparando nuestra nueva web. Muy pronto, aquí.",
           "Mientras tanto, escríbenos:"),
    "en": ("Website under construction", "We are preparing our new website. Coming soon.",
           "In the meantime, get in touch:"),
    "gl": ("Web en construción", "Estamos a preparar a nosa nova web. Moi pronto, aquí.",
           "Mentres tanto, escríbenos:"),
    "ca": ("Web en construcció", "Estem preparant la nostra nova web. Molt aviat, aquí.",
           "Mentrestant, escriu-nos:"),
    "pt": ("Site em construção", "Estamos a preparar o nosso novo site. Muito em breve, aqui.",
           "Entretanto, escreva-nos:"),
    "eu": ("Webgunea eraikitzen", "Gure webgune berria prestatzen ari gara. Laster, hemen.",
           "Bitartean, idatz iezaguzu:"),
    "et": ("Veebileht on ehitamisel", "Valmistame ette oma uut veebilehte. Varsti siin.",
           "Seniks kirjuta meile:"),
}

CORREO = "info@imationgroup.com"
LEGAL = {"es": ("Privacidad", "Términos"), "en": ("Privacy", "Terms"), "gl": ("Privacidade", "Termos"),
         "ca": ("Privacitat", "Termes"), "pt": ("Privacidade", "Termos"), "eu": ("Pribatutasuna", "Baldintzak"),
         "et": ("Privaatsus", "Tingimused")}

ESTILO = """<style>
.ec{min-height:100vh;display:flex;align-items:center;justify-content:center;padding:32px 24px;
  background:linear-gradient(135deg,#f0f9ff 0%,#e6f7f7 50%,#f0f9ff 100%);
  font-family:Inter,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;color:#1a1a2e;text-align:center;margin:0}
.ec__caja{max-width:620px}
.ec__logo{width:72px;height:72px;margin:0 auto 28px;display:block}
.ec__marca{font-weight:700;font-size:1.4rem;margin-bottom:28px;background:linear-gradient(135deg,#06c 0%,#00a5a8 100%);
  -webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent}
.ec h1{font-size:clamp(2rem,6vw,3rem);line-height:1.15;margin:0 0 16px;background:linear-gradient(135deg,#06c 0%,#00a5a8 100%);
  -webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent}
.ec p{color:#6b7280;font-size:1.15rem;margin:0 0 10px;line-height:1.6}
.ec__barra{width:160px;height:6px;border-radius:6px;background:#e5e7eb;margin:28px auto;overflow:hidden}
.ec__barra i{display:block;width:40%;height:100%;border-radius:6px;background:linear-gradient(90deg,#06c,#00a5a8);
  animation:ec 1.8s ease-in-out infinite}
@keyframes ec{0%{transform:translateX(-100%)}100%{transform:translateX(260%)}}
@media (prefers-reduced-motion:reduce){.ec__barra i{animation:none;width:60%}}
.ec__contacto{display:flex;gap:12px;justify-content:center;flex-wrap:wrap;margin-top:14px}
.ec__contacto a{display:inline-block;padding:12px 22px;border-radius:999px;font-weight:600;text-decoration:none;font-size:1rem}
.ec__correo{background:linear-gradient(135deg,#06c 0%,#00a5a8 100%);color:#fff}
.ec__legal{margin-top:36px;font-size:.85rem}
.ec__legal a{color:#6b7280;margin:0 8px}
</style>"""


def cuerpo(lang: str) -> str:
    titulo, texto, contacto = TEXTOS[lang]
    return (
        '<body class="ec">' + ESTILO +
        '<main class="ec__caja">'
        '<img class="ec__logo" src="/favicon.svg" alt="" width="72" height="72">'
        '<div class="ec__marca">ImationGroup</div>'
        f"<h1>{titulo}</h1>"
        f"<p>{texto}</p>"
        '<div class="ec__barra" aria-hidden="true"><i></i></div>'
        f"<p>{contacto}</p>"
        '<div class="ec__contacto">'
        f'<a class="ec__correo" href="mailto:{CORREO}">{CORREO}</a>'
        "</div>"
        '<div class="ec__legal">'
        f'<a href="/{lang}/privacy">{LEGAL[lang][0]}</a><a href="/{lang}/terms">{LEGAL[lang][1]}</a>'
        "</div>"
        "</main></body>"
    )


def main() -> int:
    cambiadas = 0
    for lang in TEXTOS:
        for nombre in PAGINAS:
            p = RAIZ / lang / nombre
            html = p.read_text(encoding="utf-8")
            nuevo, n = re.subn(r"<body\b[^>]*>.*</body>", lambda _m: cuerpo(lang), html,
                               count=1, flags=re.S | re.I)
            if not n:
                print(f"sin <body>: {p}", file=sys.stderr)
                return 1
            p.write_text(nuevo, encoding="utf-8", newline="")
            cambiadas += 1
    print(f"{cambiadas} páginas en construcción")
    return 0


if __name__ == "__main__":
    sys.exit(main())

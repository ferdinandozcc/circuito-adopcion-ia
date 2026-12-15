"""Rehace docs/cabecera.gif, el recorrido animado del README, a partir del panel ya montado.

  python build.py && python tools/cabecera.py
Necesita playwright con chromium y Pillow.
"""
import asyncio
import os
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from playwright.async_api import async_playwright

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from circuito.panel import PASOS  # noqa: E402

FUENTE = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
TINTA = (19, 35, 58)


async def capturar() -> list[Path]:
    salida = []
    async with async_playwright() as p:
        navegador = await p.chromium.launch(executable_path=os.getenv("CHROME") or None)
        pagina = await navegador.new_page(viewport={"width": 1280, "height": 800})
        # el primer cuadro es la portada, con el asistente y una frase escrita
        await pagina.goto((RAIZ / "docs" / "index.html").as_uri())
        await pagina.fill("#di", "Siempre me discuten el reparto de presupuesto")
        salida.append(Path("/tmp/circuito-cabecera-portada.png"))
        await pagina.screenshot(path=str(salida[0]))
        await pagina.goto((RAIZ / "docs" / "equipo.html").as_uri())
        cortos = [p for p in PASOS if p[4]]
        for i in range(len(cortos)):
            if i == 0:   # la primera parada se enseña con una conversación hecha y su ficha enviada
                await pagina.fill("#c-texto", "Quiero que me cuestionen el reparto de presupuesto antes de enseñarlo")
                await pagina.press("#c-texto", "Enter")
                await pagina.click("button[data-hacer=enviar]")
            await pagina.click(f".guia button.pral >> nth={i}")   # si la parada está en la otra página, el recorrido la abre
            await pagina.wait_for_timeout(1500)
            if i == 0:   # que se vea la respuesta desde arriba, con su cadena de recetas
                await pagina.evaluate("""() => { const m = document.querySelector('.mensajes'), r = m.querySelector('.res');
                    m.scrollTop = r.offsetTop - m.offsetTop - 60;
                    document.getElementById('charla').scrollIntoView({block: 'start'}); window.scrollBy(0, -70); }""")
                await pagina.wait_for_timeout(200)
            ruta = Path(f"/tmp/circuito-cabecera-{i}.png")
            await pagina.screenshot(path=str(ruta))
            salida.append(ruta)
        await navegador.close()
    return salida


def main() -> None:
    fuente = ImageFont.truetype(FUENTE, 24)
    cuadros = []
    titulos = ["Empieza por el asistente"] + [p[1] for p in PASOS if p[4]]
    for i, (ruta, titulo) in enumerate(zip(asyncio.run(capturar()), titulos, strict=True)):
        imagen = Image.open(ruta).convert("RGB")
        ancho, alto = imagen.size
        lienzo = Image.new("RGB", (ancho, alto + 60), TINTA)
        lienzo.paste(imagen, (0, 0))
        ImageDraw.Draw(lienzo).text((28, alto + 16), titulo if i == 0 else f"{i} · {titulo}", font=fuente, fill=(255, 255, 255))
        cuadros.append(lienzo.resize((960, int((alto + 60) * 960 / ancho)), Image.LANCZOS).convert("P", palette=Image.ADAPTIVE, colors=128))
    cuadros[0].save(RAIZ / "docs" / "cabecera.gif", save_all=True, append_images=cuadros[1:],
                    duration=[3200] + [2600] * (len(cuadros) - 1), loop=0, optimize=True)
    cuadros[0].convert("RGB").save(RAIZ / "docs" / "cabecera.png")


if __name__ == "__main__":
    main()

"""Pasos en la página de la DIAN (se ejecuta con el Python del entorno, que tiene playwright)."""
import sys
from playwright.sync_api import TimeoutError as PWTimeout
from playwright.sync_api import sync_playwright

URL = "https://agendamiento.dian.gov.co/"


def lanzar(p, headless):
    """En Windows usa el Edge (o Chrome) que ya está instalado; en Mac, el Chromium de Playwright."""
    if sys.platform == "win32":
        ultimo = None
        for canal in ("msedge", "chrome"):
            try:
                return p.chromium.launch(channel=canal, headless=headless)
            except Exception as e:
                ultimo = e
        raise ultimo
    return p.chromium.launch(headless=headless)


def clic(page, texto):
    patron = r"^\s*" + r"\s*".join(texto.split()) + r"\s*$"
    page.locator(f"text=/{patron}/i >> visible=true").first.click(timeout=30000)


def recorrer(page):
    """Hace los clics hasta 'Devoluciones'. True si HAY citas."""
    page.goto(URL, wait_until="domcontentloaded", timeout=60000)
    clic(page, "Agendar cita")
    clic(page, "Persona Natural")
    clic(page, "Videoatención")
    clic(page, "Devoluciones.")
    try:
        page.get_by_text("No se encontraron especialidades").first.wait_for(state="visible", timeout=8000)
        return False
    except PWTimeout:
        return True


if __name__ == "__main__":
    modo = sys.argv[1]
    with sync_playwright() as p:
        if modo == "revisar":
            b = lanzar(p, True)
            try:
                print("HAY" if recorrer(b.new_page()) else "NOHAY")
            finally:
                b.close()
        else:  # abrir: ventana visible para que ella termine de agendar
            b = lanzar(p, False)
            pg = b.new_page()
            recorrer(pg)
            try:
                pg.wait_for_event("close", timeout=0)
            except Exception:
                pass

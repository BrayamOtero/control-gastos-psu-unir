"""Consulta del detalle de un gasto (/gastos/<id>/ver)."""
import re

import pytest
from playwright.sync_api import Page, expect

pytestmark = pytest.mark.e2e


def test_ver_detalle_desde_el_listado_muestra_todos_los_datos(page: Page, crear_gasto, fila_de):
    crear_gasto(fecha="2024-05-10", importe="12.50", categoria="Salud", descripcion="Dentista")
    page.goto("/")

    fila_de("Dentista").get_by_role("link", name="Ver").click()

    expect(page.get_by_role("heading", name="Detalle del gasto")).to_be_visible()
    expect(page.get_by_role("definition")).to_have_text(["2024-05-10", "12.50", "Salud", "Dentista"])
    expect(page.get_by_role("link", name="Editar")).to_be_visible()


def test_detalle_sin_descripcion_muestra_texto_alternativo(page: Page, crear_gasto):
    gasto = crear_gasto(descripcion="")

    page.goto(f"/gastos/{gasto['id']}/ver")

    expect(page.get_by_role("definition").last).to_have_text("Sin descripción")


def test_detalle_de_gasto_inexistente_muestra_error_y_oculta_los_datos(page: Page):
    page.goto("/gastos/999/ver")

    expect(page.get_by_role("status")).to_have_text("No existe ningún gasto con ID 999.")
    expect(page.get_by_role("definition")).to_have_count(0)
    expect(page.get_by_role("link", name="Editar")).to_have_count(0)
    page.get_by_role("link", name="Volver al listado").click()
    expect(page).to_have_url(re.compile(r"/$"))
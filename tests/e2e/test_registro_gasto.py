"""Formulario 'Registrar gasto' (/gastos/nuevo)."""
import re

import pytest
from playwright.sync_api import Page, expect

pytestmark = pytest.mark.e2e


def completar(page: Page, fecha="2024-05-10", importe="12,50", categoria="Salud", descripcion="Dentista"):
    if fecha:
        page.get_by_label("Fecha (obligatoria)").fill(fecha)
    page.get_by_label("Importe (obligatorio)").fill(importe)
    if categoria:
        page.get_by_label("Categoría (obligatoria)").select_option(categoria)
    page.get_by_label("Descripción (opcional)").fill(descripcion)


def test_registrar_gasto_valido_redirige_al_listado_y_lo_muestra(page: Page, fila_de):
    # Arrange
    page.goto("/gastos/nuevo")
    completar(page, importe="12,50")  # la coma decimal se normaliza en la UI
    # Act
    page.get_by_role("button", name="Guardar gasto").click()
    # Assert
    expect(page.get_by_text("Gasto registrado correctamente")).to_be_visible()
    fila = fila_de("Dentista")
    expect(fila).to_contain_text("2024-05-10")
    expect(fila).to_contain_text("12.50")
    expect(fila).to_contain_text("Salud")


def test_formulario_vacio_muestra_errores_enfoca_el_primer_campo_y_no_guarda(page: Page):
    page.goto("/gastos/nuevo")

    page.get_by_role("button", name="Guardar gasto").click()

    alerta = page.get_by_role("alert")
    expect(alerta).to_contain_text("Selecciona una fecha válida.")
    expect(alerta).to_contain_text("El importe debe ser numérico")
    expect(alerta).to_contain_text("Selecciona una categoría.")
    expect(page.get_by_label("Fecha (obligatoria)")).to_be_focused()
    expect(page).to_have_url(re.compile(r"/gastos/nuevo$"))
    assert page.request.get("/gastos").json() == []


@pytest.mark.parametrize("importe", ["abc", "0", "12.345"], ids=["no-numerico", "cero", "tres-decimales"])
def test_importe_invalido_muestra_mensaje_y_no_guarda(page: Page, importe):
    page.goto("/gastos/nuevo")
    completar(page, importe=importe, categoria="Ocio")

    page.get_by_role("button", name="Guardar gasto").click()

    expect(page.get_by_role("alert")).to_contain_text("El importe debe ser numérico")
    expect(page.get_by_label("Importe (obligatorio)")).to_be_focused()
    assert page.request.get("/gastos").json() == []
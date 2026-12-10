"""Resumen mensual (/resumen-mensual): totales, tabla, gráfico y mensajes."""
import re
from datetime import date

import pytest
from playwright.sync_api import Page, expect

pytestmark = pytest.mark.e2e

GRAFICO = re.compile("Distribución de gastos por categoría")


def test_resumen_del_mes_actual_muestra_total_desglose_y_grafico(page: Page, crear_gasto, fila_de):
    # Arrange
    hoy = date.today().isoformat()
    crear_gasto(fecha=hoy, importe="30.00", categoria="Ocio")
    crear_gasto(fecha=hoy, importe="10.00", categoria="Transporte")
    # Act
    page.goto("/resumen-mensual")
    # Assert
    expect(page.get_by_role("heading", name="Total mensual: 40.00")).to_be_visible()
    expect(fila_de("Ocio").get_by_role("cell")).to_have_text(["30.00", "75.00 %"])
    expect(fila_de("Transporte").get_by_role("cell")).to_have_text(["10.00", "25.00 %"])
    expect(fila_de("Vivienda").get_by_role("cell")).to_have_text(["0.00", "0.00 %"])
    expect(page.get_by_role("img", name=GRAFICO)).to_be_visible()
    datos = page.evaluate("Chart.getChart(document.getElementById('grafico')).data.datasets[0].data")
    # Orden alfabético: Alimentación, Ocio, Otros, Salud, Servicios, Transporte, Vivienda
    assert datos == [0, 3000, 0, 0, 0, 1000, 0]


def test_cambiar_de_mes_actualiza_el_resumen_y_los_mensajes(page: Page, crear_gasto, fila_de):
    crear_gasto(fecha="2024-05-15", importe="80.00", categoria="Vivienda")
    crear_gasto(fecha="2024-05-20", importe="20.00", categoria="Salud")
    page.goto("/resumen-mensual")
    estado = page.get_by_role("status")
    # Mes actual sin gastos
    expect(estado).to_have_text("No hay gastos registrados en este mes")
    expect(page.get_by_role("heading", name="Total mensual: 0.00")).to_be_visible()
    expect(page.get_by_role("img", name=GRAFICO)).to_be_hidden()

    page.get_by_label("Mes", exact=True).fill("2024-05")

    expect(page.get_by_role("heading", name="Total mensual: 100.00")).to_be_visible()
    expect(fila_de("Vivienda").get_by_role("cell")).to_have_text(["80.00", "80.00 %"])
    expect(fila_de("Salud").get_by_role("cell")).to_have_text(["20.00", "20.00 %"])
    expect(page.get_by_role("img", name=GRAFICO)).to_be_visible()
    expect(estado).to_be_empty()


def test_mes_posterior_al_actual_muestra_validacion_y_oculta_el_resumen(page: Page):
    page.goto("/resumen-mensual")

    page.get_by_label("Mes", exact=True).fill("2999-01")

    expect(page.get_by_role("status")).to_have_text(
        "Selecciona un mes válido que no sea posterior al mes actual."
    )
    expect(page.get_by_role("heading", name=re.compile("Total mensual"))).to_be_hidden()
    expect(page.get_by_role("img", name=GRAFICO)).to_be_hidden()
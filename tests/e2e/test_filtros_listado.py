"""Listado: aplicar, combinar y limpiar filtros; sin resultados; filtros en la URL."""
import re

import pytest
from playwright.sync_api import Page, expect

pytestmark = pytest.mark.e2e


@pytest.fixture
def datos(crear_gasto):
    crear_gasto(fecha="2024-05-10", importe="10.00", categoria="Ocio", descripcion="Cine con amigos")
    crear_gasto(fecha="2024-05-12", importe="5.00", categoria="Transporte", descripcion="Bus al trabajo")
    crear_gasto(fecha="2024-04-20", importe="20.00", categoria="Ocio", descripcion="Cine abril")


def test_aplicar_filtros_combinados_y_limpiarlos(page: Page, datos, filas, fila_de):
    # Arrange
    page.goto("/")
    expect(filas).to_have_count(3)
    expect(filas.first).to_contain_text("Bus al trabajo")  # más reciente primero
    # Act: filtrar
    page.get_by_label("Mes", exact=True).fill("2024-05")
    page.get_by_label("Categoría").select_option("Ocio")
    page.get_by_role("button", name="Filtrar", exact=True).click()
    # Assert: solo coincide el gasto de mayo y categoría Ocio
    expect(filas).to_have_count(1)
    expect(fila_de("Cine con amigos")).to_be_visible()
    expect(page).to_have_url(re.compile(r"mes=2024-05&categoria=Ocio"))
    # Act: limpiar
    page.get_by_role("button", name="Limpiar filtros").click()
    # Assert
    expect(filas).to_have_count(3)
    expect(page.get_by_label("Mes", exact=True)).to_have_value("")
    expect(page.get_by_label("Categoría")).to_have_value("")
    expect(page).not_to_have_url(re.compile(r"categoria="))


def test_busqueda_por_descripcion_ignora_mayusculas(page: Page, datos, filas):
    page.goto("/")

    page.get_by_label("Descripción").fill("CINE")
    page.get_by_role("button", name="Filtrar", exact=True).click()

    expect(filas).to_have_count(2)
    expect(page.get_by_role("row").filter(has_text="Bus al trabajo")).to_have_count(0)


def test_filtro_sin_coincidencias_muestra_mensaje_y_oculta_la_tabla(page: Page, datos, filas):
    page.goto("/")
    expect(filas).to_have_count(3)

    page.get_by_label("Descripción").fill("inexistente")
    page.get_by_role("button", name="Filtrar", exact=True).click()

    expect(page.get_by_text("No se encontraron gastos")).to_be_visible()
    expect(page.get_by_role("table")).to_be_hidden()
    expect(filas).to_have_count(0)


def test_filtros_de_la_url_se_restauran_y_se_conservan_al_volver_del_detalle(page: Page, datos, filas):
    page.goto("/?categoria=Ocio&q=cine")
    expect(page.get_by_label("Categoría")).to_have_value("Ocio")
    expect(page.get_by_label("Descripción")).to_have_value("cine")
    expect(filas).to_have_count(2)

    filas.first.get_by_role("link", name="Ver").click()
    page.get_by_role("link", name="Volver al listado").click()

    expect(page.get_by_label("Categoría")).to_have_value("Ocio")
    expect(filas).to_have_count(2)
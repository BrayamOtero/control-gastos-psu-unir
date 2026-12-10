"""Eliminación desde el listado, con confirmación y cancelación."""
import pytest
from playwright.sync_api import Page, expect

pytestmark = pytest.mark.e2e

MENSAJE = "¿Quieres eliminar este gasto? Esta acción no se puede deshacer."


def test_cancelar_la_confirmacion_conserva_el_gasto(page: Page, crear_gasto, fila_de):
    # Arrange
    crear_gasto(descripcion="Cine")
    page.goto("/")
    mensajes = []
    page.once("dialog", lambda d: (mensajes.append(d.message), d.dismiss()))
    # Act
    fila_de("Cine").get_by_role("button", name="Eliminar").click()
    # Assert
    assert mensajes == [MENSAJE]
    expect(fila_de("Cine")).to_be_visible()
    expect(fila_de("Cine").get_by_role("button", name="Eliminar")).to_be_enabled()
    assert len(page.request.get("/gastos").json()) == 1


def test_aceptar_la_confirmacion_elimina_solo_el_gasto_seleccionado(page: Page, crear_gasto, fila_de, filas):
    crear_gasto(descripcion="Cine")
    crear_gasto(descripcion="Bus")
    page.goto("/")
    mensajes = []
    page.once("dialog", lambda d: (mensajes.append(d.message), d.accept()))

    fila_de("Cine").get_by_role("button", name="Eliminar").click()

    assert mensajes == [MENSAJE]
    expect(fila_de("Cine")).to_have_count(0)
    expect(filas).to_have_count(1)
    expect(fila_de("Bus")).to_be_visible()
    assert [g["descripcion"] for g in page.request.get("/gastos").json()] == ["Bus"]


def test_eliminar_el_ultimo_gasto_muestra_mensaje_de_listado_vacio(page: Page, crear_gasto, fila_de):
    crear_gasto(descripcion="Cine")
    page.goto("/")
    page.once("dialog", lambda d: d.accept())

    fila_de("Cine").get_by_role("button", name="Eliminar").click()

    expect(page.get_by_text("No se encontraron gastos")).to_be_visible()
    expect(page.get_by_role("table")).to_be_hidden()
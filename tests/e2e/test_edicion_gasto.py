"""Formulario 'Editar gasto' (/gastos/<id>/editar)."""
import pytest
from playwright.sync_api import Page, expect

pytestmark = pytest.mark.e2e


def test_editar_gasto_precarga_datos_guarda_cambios_y_actualiza_el_listado(page: Page, crear_gasto, fila_de):
    # Arrange
    gasto = crear_gasto(fecha="2024-05-10", importe="10.00", categoria="Ocio", descripcion="Dentista")
    page.goto("/")
    fila_de("Dentista").get_by_role("link", name="Editar").click()
    importe = page.get_by_label("Importe (obligatorio)")
    expect(importe).to_have_value("10.00")  # espera a que termine la carga
    expect(page.get_by_label("Fecha (obligatoria)")).to_have_value("2024-05-10")
    expect(page.get_by_label("Categoría (obligatoria)")).to_have_value("Ocio")
    expect(page.get_by_label("Descripción (opcional)")).to_have_value("Dentista")
    # Act
    importe.fill("25,75")
    page.get_by_label("Categoría (obligatoria)").select_option("Salud")
    page.get_by_role("button", name="Guardar cambios").click()
    # Assert
    expect(page.get_by_text("Gasto actualizado correctamente")).to_be_visible()
    fila = fila_de("Dentista")
    expect(fila).to_contain_text("25.75")
    expect(fila).to_contain_text("Salud")
    guardado = page.request.get(f"/gastos/{gasto['id']}").json()
    assert (guardado["importe"], guardado["categoria"]) == (25.75, "Salud")


def test_editar_con_importe_invalido_muestra_error_y_conserva_el_registro(page: Page, crear_gasto):
    gasto = crear_gasto(importe="10.00")
    page.goto(f"/gastos/{gasto['id']}/editar")
    importe = page.get_by_label("Importe (obligatorio)")
    expect(importe).to_have_value("10.00")

    importe.fill("0")
    page.get_by_role("button", name="Guardar cambios").click()

    expect(page.get_by_role("alert")).to_contain_text("El importe debe ser numérico")
    expect(importe).to_be_focused()
    assert page.request.get(f"/gastos/{gasto['id']}").json()["importe"] == 10.0
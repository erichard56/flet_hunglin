import flet as ft
from io import BytesIO
import base64

import settings

class State:
    grado: int = 0

qn = State()

def mostrar_grados():
    q1 = f'SELECT id FROM bosquetaoista_tipoestado WHERE nombre = "Activo"'
    settings.cursor.execute(q1)
    activo = settings.cursor.fetchone()
    q1 = f'SELECT id FROM bosquetaoista_tipoestado WHERE nombre = "No Activo"'
    settings.cursor.execute(q1)
    noactivo = settings.cursor.fetchone()
    q1 = f'SELECT id FROM bosquetaoista_tipoestado WHERE nombre = "Fallecido"'
    settings.cursor.execute(q1)
    fallecido = settings.cursor.fetchone()

    q1 = f'SELECT id, nombre FROM bosquetaoista_grado ORDER BY id'
    settings.cursor.execute(q1)
    grados = []
    xgrados = settings.cursor.fetchall()
    for grado in xgrados:
        q1 = f'SELECT COUNT(*) FROM bosquetaoista_persona WHERE grado_id = {grado[0]} AND estado_id = {activo[0]}'
        settings.cursor.execute(q1)
        activos = settings.cursor.fetchone()
        if (not activos):
            activos = [0]
        q1 = f'SELECT COUNT(*) FROM bosquetaoista_persona WHERE grado_id = {grado[0]} AND estado_id = {noactivo[0]}'
        settings.cursor.execute(q1)
        noactivos = settings.cursor.fetchone()
        if (not noactivos):
            noactivos = [0]
        q1 = f'SELECT COUNT(*) FROM bosquetaoista_persona WHERE grado_id = {grado[0]} AND estado_id = {fallecido[0]}'
        settings.cursor.execute(q1)
        fallecidos = settings.cursor.fetchone()
        if (not fallecidos):
            fallecidos = [0]
        grados.append([grado[0], grado[1], activos[0], noactivos[0], fallecidos[0]])

    settings.contenido.content = ft.Column(
    [
        ft.Button(content="Nuevo Grado", on_click=nuevo_grado, bgcolor=ft.Colors.BLUE, width=200),
        ft.DataTable(
            columns=[
                ft.DataColumn(label="ID", visible=False),
                ft.DataColumn(label="Nombre"),
                ft.DataColumn(label="Activos"),
                ft.DataColumn(label="No Activos"),
                ft.DataColumn(label="Fallecidos"),
            ],
            rows=[
                ft.DataRow(
					on_select_change=lambda e: modificar_grado(e),
                    cells=[
                        ft.DataCell(ft.Text(grado[0]), visible=False),
                        ft.DataCell(ft.Text(grado[1])),
                        ft.DataCell(ft.Text(grado[2])),
                        ft.DataCell(ft.Text(grado[3])),
                        ft.DataCell(ft.Text(grado[4]), show_edit_icon=True),
                    ]
                ) for grado in grados
            ]
        ) 
    ],
    scroll=ft.ScrollMode.AUTO) if settings.log_usuario.value != '' else ft.Text(f"Debe Ingresar primero")

qid = ft.TextField(label="id", width=200, visible=False)
qgrado = ft.TextField(label="Grado", width=200)

def modificar_grado(e):
    try:
        qn.grado = e.control.cells[0].content.value
    except:
        pass
    q1 = f'SELECT id, nombre FROM bosquetaoista_grado WHERE id = {qn.grado}'
    settings.cursor.execute(q1)
    grado = settings.cursor.fetchone()
    qid.value = grado[0]
    qgrado.value = grado[1]
    settings.contenido.content = ft.Column(
		[
            ft.Divider(),
            ft.Row([
                qid, qgrado, btn_cancelar, btn_grabar,
            ]),
            ft.Divider(),
		],
		scroll = ft.ScrollMode.AUTO
	)


def nuevo_grado():
	qid.value = 0
	qgrado.value = ''
	settings.contenido.content = ft.Column(
		[
			qid, qgrado, 
			ft.Row([
				btn_cancelar, btn_grabar
			])
		], 
		scroll = ft.ScrollMode.AUTO
	)

def grabar_grado():
	if (qid.value == 0):
		q1 = f'INSERT INTO bosquetaoista_grado (nombre) VALUES ("{qgrado.value}")'
	else:
		q1 = f'UPDATE bosquetaoista_grado SET nombre = "{qgrado.value}" WHERE id = {qid.value}'
	settings.cursor.execute(q1)
	settings.mydb.commit()
	mostrar_grados()

btn_cancelar = ft.Button(content="Cancelar", on_click=mostrar_grados, bgcolor=ft.Colors.BLUE, width=200)
btn_grabar = ft.Button(content="Grabar", on_click=grabar_grado, bgcolor=ft.Colors.BLUE, width=200)

qestado = ft.Dropdown(
    value=1,
    options=[
        ft.DropdownOption(key=0, text='Todos'),
        ft.DropdownOption(key=1, text='Activos'),
        ft.DropdownOption(key=3, text='Fallecidos'),
        ft.DropdownOption(key=2, text='No Activos')
    ],
    on_select=modificar_grado
)

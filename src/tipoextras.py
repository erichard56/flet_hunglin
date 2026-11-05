import flet as ft
import settings
import login


def mostrar_tipoextras():
	q1 = f'SELECT * FROM bosquetaoista_tipoextra ORDER BY nombre'
	settings.cursor.execute(q1)
	tipoextras = settings.cursor.fetchall()
	settings.contenido.content = ft.Column(
	[
		ft.Button(content="Nuevo Tipo Extra", on_click=nuevo_tipoextra, bgcolor=ft.Colors.BLUE, width=200),
		ft.DataTable(
			columns=[
				ft.DataColumn(label="ID", visible=False),
				ft.DataColumn(label="Nombre"),
				ft.DataColumn(label="Descripcion"),
			],
			rows=[
				ft.DataRow(
					on_select_change=lambda e: modificar_tipoextras(e),
					cells=[
						ft.DataCell(ft.Text(tipoextra[0]), visible=False),
						ft.DataCell(
							ft.Container(
								width=120,
								content=ft.Text(tipoextra[1])
							),
						),
						ft.DataCell(ft.Text(tipoextra[2]), show_edit_icon=True),
					]
				) for tipoextra in tipoextras
			]
		) 
	],
	scroll=ft.ScrollMode.AUTO) if settings.log_usuario.value != '' else ft.Text(f"Debe Ingresar primero")


qid = ft.TextField(label="id", width=200, visible=False)
qnombre = ft.TextField(label="Nombre", width=200)
qdescripcion = ft.TextField(label="Descripción", width=800)

def modificar_tipoextras(e):
	q1 = f'SELECT * FROM bosquetaoista_tipoextra WHERE id = {e.control.cells[0].content.value}'
	settings.cursor.execute(q1)
	tipoextra = settings.cursor.fetchone()
	qid.value = tipoextra[0]
	qnombre.value = tipoextra[1]
	qdescripcion.value = tipoextra[2]
	settings.contenido.content = ft.Column(
		[
			qid, qnombre, qdescripcion, 
			ft.Row([
				btn_cancelar, btn_grabar
			])
		], 
		scroll = ft.ScrollMode.AUTO
	)

def nuevo_tipoextra():
	qid.value = 0
	qnombre.value = ''
	qdescripcion.value = ''
	settings.contenido.content = ft.Column(
		[
			qid, qnombre, qdescripcion, 
			ft.Row([
				btn_cancelar, btn_grabar
			])
		], 
		scroll = ft.ScrollMode.AUTO
	)

def grabar_tipoextras():
	if (qid.value == 0):
		q1 = f'INSERT INTO bosquetaoista_tipoextra (nombre, descripcion) VALUES ("{qnombre.value}", "{qdescripcion.value}")'
	else:
		q1 = f'UPDATE bosquetaoista_tipoextra SET nombre = "{qnombre.value}", descripcion = "{qdescripcion.value}" WHERE id = {qid.value}'
	settings.cursor.execute(q1)
	settings.mydb.commit()
	mostrar_tipoextras()

btn_cancelar = ft.Button(content="Cancelar", on_click=mostrar_tipoextras, bgcolor=ft.Colors.BLUE, width=200)
btn_grabar = ft.Button(content="Grabar", on_click=grabar_tipoextras, bgcolor=ft.Colors.BLUE, width=200)



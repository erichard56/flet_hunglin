import flet as ft
import settings
import login


def mostrar_tipoeventos():
	q1 = f'SELECT * FROM bosquetaoista_tipoevento ORDER BY nombre'
	settings.cursor.execute(q1)
	tipoeventos = settings.cursor.fetchall()
	settings.contenido.content = ft.Column(
	[
		ft.Button(content="Nuevo Tipo Evento", on_click=nuevo_tipoevento, bgcolor=ft.Colors.BLUE, width=200),
		ft.DataTable(
			columns=[
				ft.DataColumn(label="ID", visible=False),
				ft.DataColumn(label="Nombre"),
				ft.DataColumn(label="Descripcion"),
			],
			rows=[
				ft.DataRow(
					on_select_change=lambda e: modificar_tipoevento(e),
					cells=[
						ft.DataCell(ft.Text(tipoevento[0]), visible=False),
						ft.DataCell(
							ft.Container(
								width=120,
								content=ft.Text(tipoevento[1])
							),
						),
						ft.DataCell(ft.Text(tipoevento[2]), show_edit_icon=True),
					]
				) for tipoevento in tipoeventos
			]
		) 
	],
	scroll=ft.ScrollMode.AUTO) if settings.log_usuario.value != '' else ft.Text(f"Debe Ingresar primero")


qid = ft.TextField(label="id", width=200, visible=False)
qnombre = ft.TextField(label="Nombre", width=200)
qdescripcion = ft.TextField(label="Descripción", width=800)

def modificar_tipoevento(e):
	q1 = f'SELECT id, nombre, descripcion FROM bosquetaoista_tipoevento WHERE id = {e.control.cells[0].content.value}'
	settings.cursor.execute(q1)
	tipoevento = settings.cursor.fetchone()
	qid.value = tipoevento[0]
	qnombre.value = tipoevento[1]
	qdescripcion.value = tipoevento[2]
	settings.contenido.content = ft.Column(
		[
			qid, qnombre, qdescripcion, 
			ft.Row([
				btn_cancelar, btn_grabar
			])
		], 
		scroll = ft.ScrollMode.AUTO
	)

def nuevo_tipoevento():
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

def grabar_tipoevento():
	if (qid.value == 0):
		q1 = f'INSERT INTO bosquetaoista_tipoevento (nombre, descripcion) VALUES ("{qnombre.value}", "{qdescripcion.value}")'
	else:
		q1 = f'UPDATE bosquetaoista_tipoevento SET nombre = "{qnombre.value}", descripcion = "{qdescripcion.value}" WHERE id = {qid.value}'
	settings.cursor.execute(q1)
	settings.mydb.commit()
	mostrar_tipoeventos()

btn_cancelar = ft.Button(content="Cancelar", on_click=mostrar_tipoeventos, bgcolor=ft.Colors.BLUE, width=200)
btn_grabar = ft.Button(content="Grabar", on_click=grabar_tipoevento, bgcolor=ft.Colors.BLUE, width=200)



import flet as ft
import settings
import login


def mostrar_tipoeventos():
	q1 = f'SELECT * FROM bosquetaoista_tipoevento ORDER BY nombre'
	settings.cursor.execute(q1)
	tipoeventos = settings.cursor.fetchall()
	settings.contenido.content = ft.Column(
	[
		ft.Button(content="Nuevo Tipo Evento", on_click=neomod_tipoevento, bgcolor=ft.Colors.BLUE, width=200),
		ft.DataTable(
			columns=[
				ft.DataColumn(label="ID", visible=False),
				ft.DataColumn(label="Nombre"),
				ft.DataColumn(label="Descripcion"),
			],
			rows=[
				ft.DataRow(
					on_select_change=lambda e: neomod_tipoevento(e),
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
	scroll=ft.ScrollMode.AUTO) if int(settings.log_privs) & settings.IS_SUPER == True else settings.state.pagina.show_dialog(ft.SnackBar(ft.Text("No tiene privilegios para acceder a esta opción")))


qid = ft.TextField(label="id", width=200, visible=False)
qnombre = ft.TextField(label="Nombre", width=200)
qdescripcion = ft.TextField(label="Descripción", width=800)

def neomod_tipoevento(e):
	try:
		qid.value = e.control.cells[0].content.value
		q1 = f'SELECT id, nombre, descripcion FROM bosquetaoista_tipoevento WHERE id = {e.control.cells[0].content.value}'
		settings.cursor.execute(q1)
		tipoevento = settings.cursor.fetchone()
		qnombre.value = tipoevento[1]
		qdescripcion.value = tipoevento[2]
	except:
		qid.value = 0
		qnombre.value = ''
		qdescripcion.value = ''
	settings.contenido.content = ft.Column(
		[
			qid, qnombre, qdescripcion, 
			ft.Row([
				btn_volver, btn_borrar, btn_grabar
			])
		], 
		scroll = ft.ScrollMode.AUTO
	)

def borrar_tipoevento(e):
    q1 = f'DELETE FROM bosquetaoista_tipoevento WHERE id = {qid.value}'
    try:
        settings.cursor.execute(q1)
        settings.mydb.commit()
    except:
        settings.state.pagina.show_dialog(ft.SnackBar(ft.Text('Error borrando Tipo de Evento')))
    mostrar_tipoeventos()

def grabar_tipoevento():
	if (qid.value == 0):
		q1 = f'INSERT INTO bosquetaoista_tipoevento (nombre, descripcion) VALUES ("{qnombre.value}", "{qdescripcion.value}")'
	else:
		q1 = f'UPDATE bosquetaoista_tipoevento SET nombre = "{qnombre.value}", descripcion = "{qdescripcion.value}" WHERE id = {qid.value}'
	settings.cursor.execute(q1)
	settings.mydb.commit()
	mostrar_tipoeventos()

btn_volver = ft.Button(content="Volver", on_click=mostrar_tipoeventos, bgcolor=ft.Colors.BLUE, width=200)
btn_borrar = ft.Button(content="Borrar", on_click=borrar_tipoevento, bgcolor=ft.Colors.RED, width=200)
btn_grabar = ft.Button(content="Grabar", on_click=grabar_tipoevento, bgcolor=ft.Colors.BLUE, width=200)



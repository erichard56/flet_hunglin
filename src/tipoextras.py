import flet as ft
import settings
import login


def mostrar_tipoextras():
	q1 = f'SELECT * FROM bosquetaoista_tipoextra ORDER BY nombre'
	settings.cursor.execute(q1)
	tipoextras = settings.cursor.fetchall()
	settings.contenido.content = ft.Column(
	[
		ft.Button(content="Nuevo Tipo Extra", on_click=neomod_tipoextra, bgcolor=ft.Colors.BLUE, width=200),
		ft.DataTable(
			columns=[
				ft.DataColumn(label="ID", visible=False),
				ft.DataColumn(label="Nombre"),
				ft.DataColumn(label="Descripcion"),
			],
			rows=[
				ft.DataRow(
					on_select_change=lambda e: neomod_tipoextra(e),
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
	scroll=ft.ScrollMode.AUTO) if int(settings.log_privs) & settings.IS_SUPER == True else settings.state.pagina.show_dialog(ft.SnackBar(ft.Text("No tiene privilegios para acceder a esta opción")))


qid = ft.TextField(label="id", width=200, visible=False)
qnombre = ft.TextField(label="Nombre", width=200)
qdescripcion = ft.TextField(label="Descripción", width=800)

def neomod_tipoextra(e):
	try:
		qid.value = e.control.cells[0].content.value
		q1 = f'SELECT * FROM bosquetaoista_tipoextra WHERE id = {e.control.cells[0].content.value}'
		settings.cursor.execute(q1)
		tipoextra = settings.cursor.fetchone()
		qnombre.value = tipoextra[1]
		qdescripcion.value = tipoextra[2]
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

def borrar_tipoextra(e):
	q1 = f'DELETE FROM bosquetaoista_tipoextra WHERE id = {qid.value}'
	try:
		settings.cursor.execute(q1)
		settings.mydb.commit()
	except:
		settings.state.pagina.show_dialog(ft.SnackBar(ft.Text('Error borrando Tipo de Extra')))
	mostrar_tipoextras()

def grabar_tipoextra():
	if (qid.value == 0):
		q1 = f'INSERT INTO bosquetaoista_tipoextra (nombre, descripcion) VALUES ("{qnombre.value}", "{qdescripcion.value}")'
	else:
		q1 = f'UPDATE bosquetaoista_tipoextra SET nombre = "{qnombre.value}", descripcion = "{qdescripcion.value}" WHERE id = {qid.value}'
	settings.cursor.execute(q1)
	settings.mydb.commit()
	mostrar_tipoextras()

btn_volver = ft.Button(content="Volver", on_click=mostrar_tipoextras, bgcolor=ft.Colors.BLUE, width=200)
btn_borrar = ft.Button(content="Borrar", on_click=borrar_tipoextra, bgcolor=ft.Colors.RED, width=200)
btn_grabar = ft.Button(content="Grabar", on_click=grabar_tipoextra, bgcolor=ft.Colors.BLUE, width=200)

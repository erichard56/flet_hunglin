import flet as ft
import flet_datatable2 as ftd
import settings


def mostrar_casas():
    q1 = f'SELECT id FROM bosquetaoista_tipoestado WHERE nombre = "Activo"'
    settings.cursor.execute(q1)
    activo = settings.cursor.fetchone()
    q1 = f'SELECT id FROM bosquetaoista_tipoestado WHERE nombre = "No Activo"'
    settings.cursor.execute(q1)
    noactivo = settings.cursor.fetchone()
    q1 = f'SELECT id FROM bosquetaoista_tipoestado WHERE nombre = "Fallecido"'
    settings.cursor.execute(q1)
    fallecido = settings.cursor.fetchone()

    if (int(settings.ddcasaestadoTodos.value) == 2):
        q1 = f'SELECT id, nombre, direccion FROM bosquetaoista_casa ORDER BY nombre'
    else:
        q1 = f'SELECT id, nombre, direccion FROM bosquetaoista_casa WHERE activa = {settings.ddcasaestadoTodos.value} ORDER BY nombre'

    settings.cursor.execute(q1)
    casas = []
    xcasas = settings.cursor.fetchall()
    for casa in xcasas:
        q1 = f'SELECT COUNT(*) FROM bosquetaoista_persona WHERE casa_practica_id = {casa[0]} AND estado_id = {activo[0]}'
        settings.cursor.execute(q1)
        activos = settings.cursor.fetchone()
        if (not activos):
            activos = [0]
        q1 = f'SELECT COUNT(*) FROM bosquetaoista_persona WHERE casa_practica_id = {casa[0]} AND estado_id = {noactivo[0]}'
        settings.cursor.execute(q1)
        noactivos = settings.cursor.fetchone()
        if (not noactivos):
            noactivos = [0]
        q1 = f'SELECT COUNT(*) FROM bosquetaoista_persona WHERE casa_practica_id = {casa[0]} AND estado_id = {fallecido[0]}'
        settings.cursor.execute(q1)
        fallecidos = settings.cursor.fetchone()
        if (not fallecidos):
            fallecidos = [0]
        q1 = f'SELECT CONCAT(apellido, ", ", nombre) FROM bosquetaoista_persona WHERE responsable_casa_id = {casa[0]}'
        settings.cursor.execute(q1)
        respos = settings.cursor.fetchall()
        responsables = []
        for resp in respos:
            responsables.append(resp[0])
        casas.append([casa[0], casa[1], casa[2], ' // '.join(responsables), ' / '.join([str(activos[0]), str(noactivos[0]), str(fallecidos[0])])])
    settings.contenido.content = ft.Column(
    [
        ft.Row([
            settings.ddcasaestadoTodos,
            ft.Button(content="Nueva Casa", on_click=neomod_casa, bgcolor=ft.Colors.BLUE, width=200),
        ]),
        ftd.DataTable2(
            columns=[
                ftd.DataColumn2(label="ID", visible=False),
                ftd.DataColumn2(label="Nombre"),
                ftd.DataColumn2(label="Dirección"),
                ftd.DataColumn2(label="Responsables"),
                ftd.DataColumn2(label="Alumnos (A/N/F)"),
            ],
            rows=[
                ftd.DataRow2(
					on_select_change=lambda e: neomod_casa(e),
                    cells=[
                        ft.DataCell(ft.Text(casa[0]), visible=False),
                        ft.DataCell(ft.Text(casa[1])),
                        ft.DataCell(ft.Text(casa[2])),
                        ft.DataCell(ft.Text(casa[3])),
                        ft.DataCell(ft.Text(casa[4]), show_edit_icon=True),
                    ]
                ) for casa in casas
            ]
        ) 
    ],
    scroll=ft.ScrollMode.AUTO) if int(settings.log_privs) & settings.IS_SUPER == True else settings.state.pagina.show_dialog(ft.SnackBar(ft.Text("No tiene privilegios para acceder a esta opción")))

qid = ft.TextField(label="id", width=200, visible=False)
qnombre = ft.TextField(label="Nombre", width=300)
qdireccion = ft.TextField(label="Nombre", width=500)

def borrar_casa(e):
    q1 = f'DELETE FROM bosquetaoista_casa WHERE id = {qid.value}'
    try:
        settings.cursor.execute(q1)
        settings.mydb.commit()
    except:
        settings.state.pagina.show_dialog(ft.SnackBar(ft.Text('Error borrando Casa')))
    mostrar_casas()

def neomod_casa(e):
    try:
        qid.value = e.control.cells[0].content.value
        q1 = f'SELECT id, nombre, direccion, activa FROM bosquetaoista_casa WHERE id = {e.control.cells[0].content.value}'
        settings.cursor.execute(q1)
        casa = settings.cursor.fetchone()
        qnombre.value = casa[1]
        qdireccion.value = casa[2]
        settings.ddcasaestadoTodos.value = casa[3]
    except:
        qid.value = 0
        qnombre.value = ''
        qdireccion.value = ''
    settings.contenido.content = ft.Column(
		[
            ft.Divider(),
			qid, qnombre, qdireccion, 
			ft.Row([
				settings.ddcasaestado, btn_volver, btn_borrar, btn_grabar
			]),
            ft.Divider(),
		],
		scroll = ft.ScrollMode.AUTO
	)

def grabar_casa():
	if (qid.value == 0):
		q1 = f'INSERT INTO bosquetaoista_casa (nombre, direccion, activa) VALUES ("{qnombre.value}", "{qdireccion.value}", {settings.ddcasaestado.value})'
	else:
		q1 = f'UPDATE bosquetaoista_casa SET nombre = "{qnombre.value}", direccion = "{qdireccion.value}", activa = {settings.ddcasaestado.value} WHERE id = {qid.value}'
	settings.cursor.execute(q1)
	settings.mydb.commit()
	mostrar_casas()

btn_volver = ft.Button(content="Volver", on_click=mostrar_casas, bgcolor=ft.Colors.BLUE, width=200)
btn_borrar = ft.Button(content="Borrar", on_click=borrar_casa, bgcolor=ft.Colors.RED, width=200)
btn_grabar = ft.Button(content="Grabar", on_click=grabar_casa, bgcolor=ft.Colors.BLUE, width=200)

settings.ddcasaestadoTodos.on_select = mostrar_casas
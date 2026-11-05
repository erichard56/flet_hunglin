import flet as ft
import flet_datatable2 as ftd
import settings


def handle_option(e):
    mostrar_casas()

qestado =ft.Dropdown(
    value=1,
    options=[
        ft.DropdownOption(key=2, text='Todas'),
        ft.DropdownOption(key=1, text='Activas'),
        ft.DropdownOption(key=0, text='No Activas')
    ],
    on_select=handle_option
)

qestado2 =ft.Dropdown(
    value=1,
    options=[
        ft.DropdownOption(key=1, text='Activa'),
        ft.DropdownOption(key=0, text='No Activa')
    ],
)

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

    if (int(qestado.value) == 2):
        q1 = f'SELECT id, nombre, direccion FROM bosquetaoista_casa ORDER BY nombre'
    else:
        q1 = f'SELECT id, nombre, direccion FROM bosquetaoista_casa WHERE activa = {qestado.value} ORDER BY nombre'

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
        casas.append([casa[0], casa[1], casa[2], ' // '.join(responsables), 
            ' / '.join(
                    [str(activos[0]), str(noactivos[0]), str(fallecidos[0])]
                    )])
            

    settings.contenido.content = ft.Column(
    [
        ft.Row([
            ft.Button(content="Nueva Casa", on_click=nueva_casa, bgcolor=ft.Colors.BLUE, width=200),
            qestado,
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
					on_select_change=lambda e: modificar_casa(e),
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
    scroll=ft.ScrollMode.AUTO) if settings.log_usuario.value != '' else ft.Text(f"Debe Ingresar primero")

qid = ft.TextField(label="id", width=200, visible=False)
qnombre = ft.TextField(label="Nombre", width=300)
qdireccion = ft.TextField(label="Nombre", width=500)

def modificar_casa(e):
    q1 = f'SELECT id, nombre, direccion, activa FROM bosquetaoista_casa WHERE id = {e.control.cells[0].content.value}'
    settings.cursor.execute(q1)
    casa = settings.cursor.fetchone()
    qid.value = casa[0]
    qnombre.value = casa[1]
    qdireccion.value = casa[2]
    qestado2.value = casa[3]

    q1 = f'SELECT A.id, A.orden, A.foto, CONCAT(A.apellido, ",", A.nombre), B.nombre FROM bosquetaoista_persona A INNER JOIN bosquetaoista_grado B on B.id = A.grado_id WHERE A.casa_practica_id = {e.control.cells[0].content.value}'
    settings.cursor.execute(q1)
    personas = settings.cursor.fetchall()
    settings.contenido.content = ft.Column(
		[
            ft.Divider(),
			qid, qnombre, qdireccion, 
			ft.Row([
				qestado2, btn_cancelar, btn_grabar
			]),
            ft.Divider(),
            ft.DataTable(
                columns=[
                    ft.DataColumn(label="ID", visible=False),
                    ft.DataColumn(label="Orden"),
                    ft.DataColumn(label="Apellido y Nombre"),
                    ft.DataColumn(label="Grado"),
                ],
                rows=[
                    ft.DataRow(
                        on_select_change=lambda e: modificar_casa(e),
                        cells=[
                            ft.DataCell(ft.Text(persona[0]), visible=False),
                            ft.DataCell(ft.Text(persona[1])),
                            ft.DataCell(
                                ft.Row
                                ([
                                    ft.Image(src=persona[2], width=100),
                                    ft.Text(persona[3]),
                                ])
                            ),
                            ft.DataCell(ft.Text(persona[4]), show_edit_icon=True),
                        ]
                    ) for persona in personas
                ]
            ) 



		],
		scroll = ft.ScrollMode.AUTO
	)

def nueva_casa():
	qid.value = 0
	qnombre.value = ''
	qdireccion.value = ''
	settings.contenido.content = ft.Column(
		[
			qid, qnombre, qdireccion,
			ft.Row([
				btn_cancelar, btn_grabar
			])
		], 
		scroll = ft.ScrollMode.AUTO
	)

def grabar_casa():
	if (qid.value == 0):
		q1 = f'INSERT INTO bosquetaoista_casa (nombre, direccion, activa) VALUES ("{qnombre.value}", "{qdireccion.value}", {qestado2.value})'
	else:
		q1 = f'UPDATE bosquetaoista_casa SET nombre = "{qnombre.value}", direccion = "{qdireccion.value}", activa = {qestado2.value} WHERE id = {qid.value}'
	settings.cursor.execute(q1)
	settings.mydb.commit()
	mostrar_casas()

btn_cancelar = ft.Button(content="Cancelar", on_click=mostrar_casas, bgcolor=ft.Colors.BLUE, width=200)
btn_grabar = ft.Button(content="Grabar", on_click=grabar_casa, bgcolor=ft.Colors.BLUE, width=200)


import flet as ft
import os

import settings

qbusqueda = ft.TextField(label="Buscar por Clave", width=200)

qcolor = ft.TextField(label="Color", width=200)

qacta_id = ft.TextField(label="id", width=200, visible=False)
qacta_libro_id = ft.TextField(label="Libro", width=200)
qacta_nroacta = ft.TextField(label="Nro de Acta", width=200)
qacta_titulo = ft.TextField(label="Titulo", width=400)
qacta_claves = ft.TextField(label="Claves", width=600)

qfolio = ft.TextField(label="Folio", width=200)

def buscar_actas():
    q1 = f'SELECT A.id, B.color, A.nro_acta, A.titulo, A.claves FROM bosquetaoista_acta A, bosquetaoista_libro B WHERE '
    if (qbusqueda.value):
        q1 += f'claves like "%{qbusqueda.value}%" AND '
    if (int(settings.ddcolores.value) > 0):
        q1 += f'libro_id = {settings.ddcolores.value} AND '
    q1 += f' B.id = A.libro_id ORDER BY B.numero, nro_acta'
    settings.cursor.execute(q1)
    actas = settings.cursor.fetchall()

    settings.contenido.content = ft.Column(
    [
        ft.Row([
            settings.ddcolores, qbusqueda, btn_buscar
        ]),
        ft.DataTable(
            columns=[
                ft.DataColumn(label="ID", visible=False),
                ft.DataColumn(label="Color"),
                ft.DataColumn(label="Nro de Acta"),
                ft.DataColumn(label="Titulo"),
                ft.DataColumn(label="Claves"),
            ],
            rows=[
                ft.DataRow(
					on_select_change=lambda e: mostrar_acta(e),
                    cells=[
                        ft.DataCell(ft.Text(acta[0]), visible=False),
                        ft.DataCell(ft.Text(acta[1])),
                        ft.DataCell(ft.Text(acta[2])),
                        ft.DataCell(ft.Text(acta[3])),
                        ft.DataCell(ft.Text(acta[4])),
                    ]
                ) for acta in actas
            ]
        ) 
    ], scroll=ft.ScrollMode.AUTO) if int(settings.log_privs) & settings.IS_SUPER == True else fsettings.state.pagina.show_dialog(ft.SnackBar(ft.Text("No tiene privilegios para acceder a esta opción")))

def borrar_folio(e):
    file = qfolio.value.split('/')
    arch = '/'.join([settings.ruta, file[2], file[3], file[4]])
    if os.path.exists(arch):
        os.remove(arch)
    mostrar_acta(qacta_id.value)


def mostrar_actas():
    q1 = f'SELECT id, nro_acta, titulo, claves FROM bosquetaoista_acta WHERE '
    if (qbusqueda.value):
        q1 += f'claves like "%{qbusqueda.value}%" AND '
    if (int(settings.ddcolores.value) > 0):
        q1 += f'libro_id = {settings.ddcolores.value} AND '
    q1 += f' 1 = 1 ORDER BY nro_acta'
    settings.cursor.execute(q1)
    actas = settings.cursor.fetchall()
    settings.contenido.content = ft.Column(
    [
        ft.DataTable(
            columns=[
                ft.DataColumn(label="ID", visible=False),
                ft.DataColumn(label="Nro de Acta"),
                ft.DataColumn(label="Titulo"),
                ft.DataColumn(label="Claves"),
            ],
            rows=[
                ft.DataRow(
					on_select_change=lambda e: mostrar_acta(e),
                    cells=[
                        ft.DataCell(ft.Text(acta[0]), visible=False),
                        ft.DataCell(ft.Text(acta[1])),
                        ft.DataCell(ft.Text(acta[2])),
                        ft.DataCell(ft.Text(acta[3]), show_edit_icon=True),
                    ]
                ) for acta in actas
            ]
        ) 
    ],
    scroll=ft.ScrollMode.AUTO) if int(settings.log_privs) & settings.IS_SUPER == True else settings.state.pagina.show_dialog(ft.SnackBar(ft.Text("No tiene privilegios para acceder a esta opción")))

btn_borrar_folio = ft.Button(content="Borrar Folio", on_click=borrar_folio, bgcolor=ft.Colors.RED, width=200)

def opciones_folio(e, folio):
    qfolio.value = folio
    settings.contenido.content = ft.Column(
    [
        ft.Column(
            expand=True,
            scroll=ft.ScrollMode.ALWAYS,
            controls = ([
                ft.Row([btn_volver, btn_borrar_folio]),
                ft.Column(ft.Image(src=folio, expand=True))
            ])
        )
    ])


def mostrar_acta(e):
    try:
        qacta_id.value = e.control.cells[0].content.value
    except:
        qacta_id.value = e
    q1 = f'SELECT A.id, B.color, A.nro_acta, A.titulo, A.claves FROM bosquetaoista_acta A, bosquetaoista_libro B WHERE B.id = A.libro_id AND A.id = {qacta_id.value} ORDER BY A.nro_acta'
    settings.cursor.execute(q1)
    acta = settings.cursor.fetchone()
    qacta_id.value = acta[0]
    qcolor = acta[1]
    qacta_nroacta.value = acta[2]
    qacta_titulo.value = acta[3]
    qacta_claves.value = acta[4]
    actaruta = '/'.join([settings.ruta, qcolor, str(qacta_nroacta.value)])
    folioruta = '/'.join(['Images/libros', qcolor, str(qacta_nroacta.value)])
    folios = []
    for folio in sorted(os.listdir(actaruta)):
        if (os.path.exists('/'.join([actaruta, folio]))):
            folios.append('/'.join([folioruta, folio]))
    settings.contenido.content = ft.Column(
        [
            ft.Divider(),
            ft.Column([
                ft.Row([
                    ft.Text('Color '),
                    ft.Text(qcolor),
                ]),
                ft.Row([
                    ft.Text('Numero de Acta '),
                    ft.Text(qacta_nroacta.value),
                ])
            ]),
            btn_volver,
            ft.Divider(),
            ft.GridView(
                expand=True,
                runs_count=5,
                max_extent=150,
                child_aspect_ratio=1.0,
                spacing=5,
                run_spacing=5,
                controls=[
                    ft.Button(None,
                        ft.Image(
                            src=folio,
                            width=200,
                        ),
                        on_click=lambda e, folio=folio: opciones_folio(e, folio),
                    ) for folio in folios
                ],
            ) if folios else ft.Text('')
        ])

btn_buscar = ft.Button(content="Buscar", on_click=buscar_actas, bgcolor=ft.Colors.BLUE, width=200)
btn_volver = ft.Button(content="Volver", on_click=buscar_actas, bgcolor=ft.Colors.BLUE, width=200)

settings.ddcolores.on_select = buscar_actas

qbusqueda.on_submit = buscar_actas
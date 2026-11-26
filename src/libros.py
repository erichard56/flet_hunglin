import flet as ft
import os

import settings

qid = ft.TextField(label="id", width=200, visible=False)
qcolor = ft.TextField(label="Color", width=200)
qnumero = ft.TextField(label="Numero", width=200)
qfecha_inicio = ft.TextField(label="Fecha de Inicio", width=200)
qfecha_cierre = ft.TextField(label="Fecha de Cierre", width=200)

qacta_id = ft.TextField(label="id", width=200, visible=False)
qacta_libro_id = ft.TextField(label="Libro", width=200)
qacta_nroacta = ft.TextField(label="Nro de Acta", width=200)
qacta_titulo = ft.TextField(label="Titulo", width=400)
qacta_claves = ft.TextField(label="Claves", width=600)

qfolio = ft.TextField(label="Folio", width=200)

# funciones necesarias para cargar los folios
async def handle_foto_pick(e: ft.Event[ft.Button]):
    settings.state.file_picker = ft.FilePicker()
    files = await settings.state.file_picker.pick_files(allow_multiple=True)
    try:
        ruta = f'libros/{qcolor.value}/' + str(qacta_nroacta.value)
        for file in files:
            await settings.state.file_picker.upload(
                files=[
                    ft.FilePickerUploadFile(
                        name=file.name,
                        upload_url=settings.state.pagina.get_upload_url(f"{ruta}/{file.name}", 600),
                    )
                ]
            ),
    except:
        pass
    neomod_acta(int(qacta_id.value))

def mostrar_libros():
    q1 = f'SELECT id, color, numero, fecha_inicio, fecha_cierre FROM bosquetaoista_libro ORDER BY numero'
    settings.cursor.execute(q1)
    xlibros = settings.cursor.fetchall()
    libros = []
    for libro in xlibros:
        q1 = f'SELECT count(*) FROM bosquetaoista_acta WHERE libro_id = {libro[0]}'
        settings.cursor.execute(q1)
        nactas = settings.cursor.fetchone()
        if (not nactas):
            nactas = [0]
        finicio = libro[3].strftime("%d/%m/%Y") if libro[3] is not None else None
        fcierre = libro[4].strftime("%d/%m/%Y") if libro[4] is not None else None
        libros.append([libro[0], libro[1], libro[2], finicio, fcierre, nactas[0]])
    settings.contenido.content = ft.Column(
    [
        ft.Button(content="Nuevo Libro", on_click=nuevo_libro, bgcolor=ft.Colors.BLUE, width=200),
        ft.DataTable(
            columns=[
                ft.DataColumn(label="ID", visible=False),
                ft.DataColumn(label="Color"),
                ft.DataColumn(label="Número"),
                ft.DataColumn(label="Fecha Inicio"),
                ft.DataColumn(label="Fecha Cierre"),
                ft.DataColumn(label="Cant.Actas"),
            ],
            rows=[
                ft.DataRow(
					on_select_change=lambda e: modificar_libro(e),
                    cells=[
                        ft.DataCell(ft.Text(libro[0]), visible=False),
                        ft.DataCell(ft.Text(libro[1])),
                        ft.DataCell(ft.Text(libro[2])),
                        ft.DataCell(ft.Text(libro[3])),
                        ft.DataCell(ft.Text(libro[4])),
                        ft.DataCell(ft.Text(libro[5]), show_edit_icon=True),
                    ]
                ) for libro in libros
            ]
        ), 
    ],
    scroll=ft.ScrollMode.AUTO) if int(settings.log_privs) & settings.IS_LIBROS == settings.IS_LIBROS else settings.state.pagina.show_dialog(ft.SnackBar(ft.Text("No tiene privilegios para acceder a esta opción")))

def nuevo_libro(e):
    qid.value = 0
    neomod_libro()

def modificar_libro(e):
    qid.value = e.control.cells[0].content.value
    neomod_libro()

def neomod_libro():
    try:
        q1 = f'SELECT id, color, numero, fecha_inicio, fecha_cierre FROM bosquetaoista_libro WHERE id = {qid.value}'
        settings.cursor.execute(q1)
        libro = settings.cursor.fetchone()
        qcolor.value = libro[1]
        qnumero.value = libro[2]
        qfecha_inicio.value = libro[3].strftime("%d/%m/%Y") if libro[3] is not None else None
        qfecha_cierre.value = libro[4].strftime("%d/%m/%Y") if libro[4] is not None else None
    except:
        qid.value = 0
        qcolor.value = ''
        qnumero.value = ''
        qfecha_inicio.value = None
        qfecha_cierre.value = None

    q1 = f'SELECT id, nro_acta, titulo, claves FROM bosquetaoista_acta WHERE libro_id = {qid.value} ORDER BY nro_acta'
    settings.cursor.execute(q1)
    actas = settings.cursor.fetchall()

    settings.contenido.content = ft.Column(
        [
            ft.Divider(),
            ft.Column([
                ft.Row([qid, qcolor, qnumero]),
                ft.Row([qfecha_inicio, qfecha_cierre]),
                ft.Row([btn_volver, btn_borrar, btn_grabar]),
            ]),
            ft.Divider(),
            ft.Button(content="Nueva Acta", on_click=nueva_acta, bgcolor=ft.Colors.BLUE, width=200),
            ft.DataTable(
                columns=[
                    ft.DataColumn(label="ID", visible=False),
                    ft.DataColumn(label="Nro de Acta"),
                    ft.DataColumn(label="Titulo"),
                    ft.DataColumn(label="Claves"),
                ],
                rows=[
                    ft.DataRow(
                        on_select_change=lambda e: modificar_acta(e),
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
        scroll = ft.ScrollMode.AUTO
    )

def borrar_libro(e):
    try:
        q1 = f'DELETE FROM bosquetaoista_libro WHERE id = {qid.value}'
        settings.cursor.execute(q1)
        settings.mydb.commit()
    except:
        settings.state.pagina.show_dialog(ft.SnackBar(ft.Text('Error borrando Libro')))
    mostrar_libros()

def grabar_libro():
    color = qcolor.value.upper()
    if (qid.value == 0):
        q1 = f'INSERT INTO bosquetaoista_libro (color, numero, fecha_inicio, fecha_cierre) VALUES ("{color}", {qnumero.value}'
        finicio = settings.convert_fecha(qfecha_inicio.value)
        q1 += f', "{finicio}"' if qfecha_inicio.value is not None else f', Null'
        fcierre = settings.convert_fecha(qfecha_cierre.value)
        q1 += f', "{fcierre}"' if qfecha_cierre.value is not None else f', Null'
        q1 += ')'
    else:
        q1 = f'UPDATE bosquetaoista_libro SET color = "{color}", numero = {qnumero.value}'
        finicio = settings.convert_fecha(qfecha_inicio.value)
        q1 += f', fecha_inicio = "{finicio}" ' if finicio is not None else f', fecha_inicio = Null '
        fcierre = settings.convert_fecha(qfecha_cierre.value)
        q1 += f', fecha_cierre = "{fcierre}" ' if fcierre is not None else f', fecha_cierre = Null '
        q1 += f' WHERE id = {qid.value}'
    settings.cursor.execute(q1)
    settings.mydb.commit()
    mostrar_libros()
    libroruta = '/'.join([settings.ruta, color])
    os.makedirs(libroruta, exist_ok=True)

btn_volver = ft.Button(content="Volver", on_click=mostrar_libros, bgcolor=ft.Colors.BLUE, width=200)
btn_borrar = ft.Button(content="Borrar", on_click=borrar_libro, bgcolor=ft.Colors.RED, width=200)
btn_grabar = ft.Button(content="Grabar", on_click=grabar_libro, bgcolor=ft.Colors.BLUE, width=200)

def nueva_acta(e):
    neomod_acta(0)

def modificar_acta(e):
    if (type(e) == int):
        qacta_id.value = int(e)
    else:
        qacta_id.value = e.control.cells[0].content.value
    neomod_acta(int(qacta_id.value))

def borrar_folio(e):
    file = qfolio.value.split('/')
    arch = '/'.join([settings.ruta, file[2], file[3], file[4]])
    if os.path.exists(arch):
        os.remove(arch)
    neomod_acta(qacta_id.value)
    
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

def volver_acta(e):
    neomod_acta(qacta_id.value)

def neomod_acta(acta_id):
    if (int(acta_id) > 0):
        qacta_id.value = int(acta_id)
        q1 = f'SELECT id, libro_id, nro_acta, titulo, claves FROM bosquetaoista_acta WHERE id = {qacta_id.value}'
        settings.cursor.execute(q1)
        acta = settings.cursor.fetchone()
        qacta_libro_id.value = acta[1]
        qacta_nroacta.value = acta[2]
        qacta_titulo.value = acta[3]
        qacta_claves.value = acta[4]
        actaruta = '/'.join([settings.ruta, qcolor.value, str(qacta_nroacta.value)])
        folioruta = '/'.join(['Images/libros', qcolor.value, str(qacta_nroacta.value)])
        folios = []
        for folio in sorted(os.listdir(actaruta)):
            if (os.path.exists('/'.join([actaruta, folio]))):
                folios.append('/'.join([folioruta, folio]))
        
    else:
        qacta_id.value = 0
        qacta_libro_id.value = 0
        qacta_nroacta.value = 0
        qacta_titulo.value = ''
        qacta_claves.value = ''
        folios = []
    settings.contenido.content = ft.Column(
        [
            ft.Divider(),
            ft.Column([
                ft.Divider(),
                ft.Row([qacta_id, qacta_nroacta, qacta_titulo]),
                ft.Row([qacta_claves]),
                ft.Row([btn_acta_volver, btn_acta_borrar, btn_acta_grabar]),
            ]),
            ft.Divider(),
            ft.Button(
                content="Agregar Folio(s)", icon=ft.Icons.FOLDER_OPEN, on_click=handle_foto_pick,
            ),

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

def borrar_acta():
    q1 = f'DELETE FROM bosquetaoista_acta WHERE id = {qacta_id.value}'
    try:
        settings.cursor.execute(q1)
        settings.mydb.commit()
    except:
        settings.state.pagina.show_dialog(ft.SnackBar(ft.Text('Error borrando Acta')))
    neomod_libro()

def grabar_acta():
    if (qacta_id.value == 0):
        q1 = f'INSERT INTO bosquetaoista_acta (libro_id, nro_acta, titulo, claves) VALUES ({qid.value}, {qacta_nroacta.value}, "{qacta_titulo.value}", "{qacta_claves.value}")'
    else:
        q1 = f'UPDATE bosquetaoista_acta SET libro_id = {qid.value}, nro_acta = {qacta_nroacta.value}, titulo = "{qacta_titulo.value}", claves = "{qacta_claves.value}" WHERE id = {qacta_id.value}'
    settings.cursor.execute(q1)
    settings.mydb.commit()
    actaruta = '/'.join([settings.ruta, qcolor.value, str(qacta_nroacta.value)])
    os.makedirs(actaruta, exist_ok=True)
    neomod_libro()

btn_acta_volver = ft.Button(content="Volver", on_click=neomod_libro, bgcolor=ft.Colors.BLUE, width=200)
btn_acta_borrar = ft.Button(content="Borrar", on_click=borrar_acta, bgcolor=ft.Colors.RED, width=200)
btn_acta_grabar = ft.Button(content="Grabar", on_click=grabar_acta, bgcolor=ft.Colors.BLUE, width=200)

btn_volver = ft.Button(content="Volver", on_click=mostrar_libros, bgcolor=ft.Colors.BLUE, width=200)

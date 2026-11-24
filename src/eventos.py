import flet as ft
import settings


ddorden = ft.Dropdown(
    label = 'Orden',
    value = 1, 
    options = [
        ft.DropdownOption(key=1, text='por Tipo'),
        ft.DropdownOption(key=2, text='por Fecha')
    ]
)

qid = ft.TextField(label="id", width=200, visible=False)
qtipo_id = ft.TextField(label="Tipo", width=200)
qnombre = ft.TextField(label="Nombre", width=300)
qdescripcion = ft.TextField(label="Descripción", width=600, max_lines=5)
qfecha = ft.TextField(label="Fecha Evento", width=200)

def borrar_evento(e):
    q1 = f'DELETE FROM bosquetaoista_evento WHERE id = {qid.value}'
    try:
        settings.cursor.execute(q1)
        settings.mydb.commit()
    except:
        settings.state.pagina.show_dialog(ft.SnackBar(ft.Text('Error borrando Evento')))
    mostrar_eventos()


def neomod_evento(e):
    try:
        qid.value = e.control.cells[0].content.value
        q1 = f'SELECT id, tipo_id, nombre, descripcion, fecha FROM bosquetaoista_evento WHERE id = {e.control.cells[0].content.value}'
        settings.cursor.execute(q1)
        evento = settings.cursor.fetchone()
        qtipo_id.value = evento[1]
        settings.ddtipoevento.value = evento[1]
        qnombre.value = evento[2]
        qdescripcion.value = evento[3]
        qfecha.value = evento[4].strftime("%d/%m/%Y")

    except:
        qid.value = 0
        qtipo_id.value = settings.ddtipoevento.value
        settings.ddtipoevento.value = qtipo_id.value
        qnombre.value = ''
        qdescripcion.value = ''
        qfecha.value = ''
    settings.contenido.content = ft.Column(
        [
            qid, settings.ddtipoevento, qnombre, qdescripcion, qfecha,
            ft.Row([btn_volver, btn_borrar, btn_grabar])
        ]
    )

def grabar_evento():
    xfecha = settings.convert_fecha(qfecha.value)
    if (qid.value == 0):
        q1 = f'INSERT INTO bosquetaoista_evento (nombre, descripcion, tipo_id, fecha) VALUES ("{qnombre.value}", "{qdescripcion.value}", {settings.ddtipoevento.value}, "{xfecha}")'
    else:
        q1 = f'UPDATE bosquetaoista_evento SET nombre = "{qnombre.value}", descripcion = "{qdescripcion.value}", tipo_id = {settings.ddtipoevento.value}, fecha = "{xfecha}" WHERE id = {qid.value}'
    settings.cursor.execute(q1)
    settings.mydb.commit()
    mostrar_eventos()


def mostrar_eventos():
    q1 = f'SELECT A.id, B.nombre, A.nombre, A.descripcion, A.fecha FROM bosquetaoista_evento A, bosquetaoista_tipoevento B WHERE b.id = a.tipo_id'
    if (int(ddorden.value) == 1):
        q1 += ' ORDER BY B.nombre'
    else:
        q1 += ' ORDER BY A.fecha'
    settings.cursor.execute(q1)
    eventos = settings.cursor.fetchall()
    settings.contenido.content = ft.Column(
    [
        ft.Row([
            ddorden,
            ft.Button(content="Nuevo Evento", on_click=neomod_evento, bgcolor=ft.Colors.BLUE, width=200),
        ]),
        ft.DataTable(
            columns=[
                ft.DataColumn(label="ID", visible=False),
                ft.DataColumn(label="Tipo"),
                ft.DataColumn(label="Nombre"),
                ft.DataColumn(label="Descripción"),
                ft.DataColumn(label="Fecha"),
            ],
            rows=[
                ft.DataRow(
					on_select_change=lambda e: neomod_evento(e),
                    cells=[
                        ft.DataCell(ft.Text(evento[0]), visible=False),
                        ft.DataCell(ft.Text(evento[1])),
                        ft.DataCell(ft.Text(evento[2])),
                        ft.DataCell(ft.Text(evento[3])),
                        ft.DataCell(ft.Text(evento[4].strftime('%d/%m/%Y')), show_edit_icon=True),
                    ]
                ) for evento in eventos
            ]
        ) 
    ],
    scroll=ft.ScrollMode.AUTO) if int(settings.log_privs) & settings.IS_SUPER == True else settings.state.pagina.show_dialog(ft.SnackBar(ft.Text("No tiene privilegios para acceder a esta opción")))

ddorden.on_select = mostrar_eventos

btn_borrar = ft.Button(content="Borrar", on_click=borrar_evento, bgcolor=ft.Colors.RED, width=200)
btn_volver = ft.Button(content="Volver", on_click=mostrar_eventos, bgcolor=ft.Colors.BLUE, width=200)
btn_grabar = ft.Button(content="Grabar", on_click=grabar_evento, bgcolor=ft.Colors.BLUE, width=200)

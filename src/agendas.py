import flet as ft
import settings

qid = ft.TextField(label="id", width=200, visible=False)
qfecha = ft.TextField(label="Fecha Evento", width=200)
qevento_id = ft.TextField(label="Descripción", width=600, max_lines=5)
qorador_id = ft.TextField(label="Nombre", width=300)

def borrar_agenda(e):
    q1 = f'DELETE FROM bosquetaoista_agenda WHERE id = {qid.value}'
    settings.cursor.execute(q1)
    settings.mydb.commit()
    mostrar_agendas()

def modificar_cursante(e):
    id = e.control.cells[0].content.value 
    q1 = f'SELECT * FROM bosquetaoista_cursante WHERE id = {id}'
    settings.cursor.execute(q1)
    tipocursante_id = settings.cursor.fetchone()
    print(cursante_id, tipocursante_id)

def neomod_agenda(e):
    try:
        qid.value = e.control.cells[0].content.value
        q1 = f'SELECT id, fecha, evento_id, orador_id FROM bosquetaoista_agenda WHERE id = {qid.value}'
        settings.cursor.execute(q1)
        agenda = settings.cursor.fetchone()
        qfecha.value = agenda[1].strftime("%d/%m/%Y")
        qevento_id.value = agenda[2]
        settings.ddevento.value = int(qevento_id.value)
        qorador_id.value = agenda[3]
        settings.ddpersona.value = (qorador_id.value)
        q1 = f'SELECT A.id, C.nombre, CONCAT(B.apellido, ", ", B.nombre), D.nombre FROM bosquetaoista_cursante A, bosquetaoista_persona B, bosquetaoista_tipocursante C, bosquetaoista_casa D WHERE A.agenda_id = {qid.value} and B.id = A.persona_id AND C.id = A.tipocursante_id AND D.id = B.casa_practica_id UNION SELECT B.id, "??", CONCAT(A.apellido, ", ", A.nombre), B.nombre FROM bosquetaoista_persona A, bosquetaoista_casa B WHERE B.id = A.casa_practica_id AND A.estado_id = 1 AND A.id not in (select persona_id from bosquetaoista_cursante where agenda_id = {qid.value}) ORDER BY 2 DESC, 3 ASC'
        settings.cursor.execute(q1)
        cursantes = settings.cursor.fetchall()
    except:
        qid.value = 0
        qfecha.value = ''
        settings.ddevento.value = 0
        settings.ddpersona.value = 0
        cursantes = []
    settings.contenido.content = ft.Column(
        [
            ft.Column([
                qid, qfecha, settings.ddevento, settings.ddpersona,
                ft.Row([btn_cancelar, btn_borrar, btn_grabar])
            ]),
            ft.Divider(),
            ft.DataTable(
                columns=[
                    ft.DataColumn(label="ID", visible=False),
                    ft.DataColumn(label="Estado"),
                    ft.DataColumn(label="Apellido y Nombre"),
                    ft.DataColumn(label="Casa de Práctica"),
                ],
                rows=[
                    ft.DataRow(
                        on_select_change=lambda e: modificar_cursante(e),
                        cells=[
                            ft.DataCell(ft.Text(cursante[0]), visible=False),
                            ft.DataCell(ft.Text(cursante[1])),
                            ft.DataCell(ft.Text(cursante[2])),
                            ft.DataCell(ft.Text( cursante[3]), show_edit_icon=True),
                        ]
                    ) for cursante in cursantes
                ] 
            ) 
        ], scroll = ft.ScrollMode.AUTO
    ) 

def grabar_agenda():
    xfecha = settings.convert_fecha(qfecha.value)
    if (qid.value == 0):
        q1 = f'INSERT INTO bosquetaoista_agenda (fecha, evento_id, orador_id) VALUES ("{xfecha}", "{settings.ddevento.value}", {settings.ddpersona.value})'
    else:
        q1 = f'UPDATE bosquetaoista_agenda SET fecha = "{xfecha}", evento_id = "{settings.ddevento.value}", orador_id = {settings.ddpersona.value} WHERE id = {qid.value}'
    settings.cursor.execute(q1)
    settings.mydb.commit()
    mostrar_agendas()

def mostrar_agendas():
    q1 = f'SELECT A.id, B.nombre, A.fecha, CONCAT(C.apellido, ", ", C.nombre) FROM bosquetaoista_agenda A, bosquetaoista_evento B, bosquetaoista_persona C WHERE B.id = A.evento_id and C.id = A.orador_id;'
    settings.cursor.execute(q1)
    agendas = settings.cursor.fetchall()
    settings.contenido.content = ft.Column(
    [
        ft.Row([
            ft.Button(content="Nuevo Agenda", on_click=neomod_agenda, bgcolor=ft.Colors.BLUE, width=200),
        ]),
        ft.DataTable(
            columns=[
                ft.DataColumn(label="ID", visible=False),
                ft.DataColumn(label="Evento"),
                ft.DataColumn(label="Fecha"),
                ft.DataColumn(label="Orador"),
            ],
            rows=[
                ft.DataRow(
					on_select_change=lambda e: neomod_agenda(e),
                    cells=[
                        ft.DataCell(ft.Text(agenda[0]), visible=False),
                        ft.DataCell(ft.Text(agenda[1])),
                        ft.DataCell(ft.Text(agenda[2].strftime('%d/%m/%Y'))),
                        ft.DataCell(ft.Text(agenda[3]), show_edit_icon=True),
                    ]
                ) for agenda in agendas
            ]
        ) 
    ],
    scroll=ft.ScrollMode.AUTO) if settings.log_is_superuser == 1 else settings.state.pagina.show_dialog(ft.SnackBar(ft.Text("No tiene privilegios para acceder a esta opción")))

btn_borrar = ft.Button(content="Borrar", on_click=borrar_agenda, bgcolor=ft.Colors.RED, width=200)
btn_cancelar = ft.Button(content="Cancelar", on_click=mostrar_agendas, bgcolor=ft.Colors.BLUE, width=200)
btn_grabar = ft.Button(content="Grabar", on_click=grabar_agenda, bgcolor=ft.Colors.BLUE, width=200)

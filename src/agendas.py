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

def modificar_estado(e, cursante, agenda_id, estado):
    if (estado == "Borrar"):
        if (cursante[0] != cursante[2]):        # quiere decir que no esta en tabla cursante
            q1 = f'DELETE FROM bosquetaoista_cursante WHERE id = {cursante[0]}'
            settings.cursor.execute(q1)
            settings.mydb.commit()
    else:
        q1 = f'SELECT id FROM bosquetaoista_tipocursante WHERE nombre = "{estado}"'
        settings.cursor.execute(q1)
        tipocursante_id = settings.cursor.fetchone()
        if (cursante[0] == cursante[2]):        # quiere decir que no esta en tabla cursante
            q1 = f'INSERT INTO bosquetaoista_cursante (agenda_id, persona_id, tipocursante_id) VALUES ({agenda_id}, {cursante[0]}, {tipocursante_id[0]})'
        else:
            q1 = f'UPDATE bosquetaoista_cursante SET tipocursante_id = {tipocursante_id[0]} WHERE id = {cursante[0]}'
        settings.cursor.execute(q1)
        settings.mydb.commit()
    mostrar_agenda(qid.value)

def nueva_agenda(e):
    mostrar_agenda(0)

def modificar_agenda(e, id):
    print(f'modificar agenda id {type(id)}-{id}-')
    mostrar_agenda(id)

def mostrar_agenda(id):
    if (int(id) != 0):
        q1 = f'SELECT id, fecha, evento_id, orador_id FROM bosquetaoista_agenda WHERE id = {id}'
        print(q1)
        settings.cursor.execute(q1)
        agenda = settings.cursor.fetchone()
        print('agenda ', agenda, qfecha.value, qevento_id.value)    #, qorador_id.value)
        qid.value = agenda[0]
        qfecha.value = agenda[1].strftime("%d/%m/%Y")
        qevento_id.value = agenda[2]
        settings.ddevento.value = int(qevento_id.value)
#        qorador_id.value = int(agenda[3])
        settings.ddpersona.value = int(agenda[3])
        q1 = f'SELECT A.id, C.nombre, B.id, CONCAT(B.apellido, ", ", B.nombre), D.nombre FROM bosquetaoista_cursante A, bosquetaoista_persona B, bosquetaoista_tipocursante C, bosquetaoista_casa D WHERE A.agenda_id = {qid.value} and B.id = A.persona_id AND C.id = A.tipocursante_id AND D.id = B.casa_practica_id UNION SELECT A.id, "??", A.id, CONCAT(A.apellido, ", ", A.nombre), B.nombre FROM bosquetaoista_persona A, bosquetaoista_casa B WHERE B.id = A.casa_practica_id AND A.estado_id = 1 AND A.id not in (select persona_id from bosquetaoista_cursante where agenda_id = {qid.value}) ORDER BY 2 DESC, 4 ASC'
        print(q1)
        settings.cursor.execute(q1)
        cursantes = settings.cursor.fetchall()
    else:
        qid.value = 0
        qfecha.value = None
        qevento_id.value = 0
        qorador_id = 0
        settings.ddevento.value = None
        settings.ddpersona.value = None
        cursantes = []
    settings.contenido.content = ft.Column(
        [
            ft.Divider(),
            ft.Column([
                ft.Row([
                    qid, qfecha, settings.ddevento
                ]), 
                settings.ddpersona,
                ft.Row([btn_volver, btn_borrar, btn_grabar])
            ]),
            ft.Divider(),
            ft.DataTable(
                columns=[
                    ft.DataColumn(label="ID", visible=False),
                    ft.DataColumn(label="Estado"),
                    ft.DataColumn(label="Apellido y Nombre"),
                    ft.DataColumn(label="Casa de Práctica"),
                    ft.DataColumn(label="Estado"),
                ],
                rows=[
                    ft.DataRow(
                        cells=[
                            ft.DataCell(ft.Text(cursante[0]), visible=False),
                            ft.DataCell(ft.Text(cursante[1])),
                            ft.DataCell(ft.Text(cursante[2])),
                            ft.DataCell(ft.Text(cursante[3])),
                            ft.DataCell(
                                content=ft.Row([
                                    ft.IconButton(
                                        icon=ft.Icons.CHECK, on_click=lambda e, cursante=cursante, agenda_id=qid.value, estado='Anotado': modificar_estado(e, cursante, agenda_id, estado)
                                    ),
                                    ft.IconButton(
                                        icon=ft.Icons.THUMB_DOWN_ALT_OUTLINED, on_click=lambda e, cursante=cursante, agenda_id=qid.value: modificar_estado(e, cursante, agenda_id, 'No Finalizado')
                                    ),
                                    ft.IconButton(
                                        icon=ft.Icons.THUMB_UP, on_click=lambda e, cursante=cursante, agenda_id=qid.value: modificar_estado(e, cursante, agenda_id, 'Finalizado')
                                    ),
                                    ft.IconButton(
                                        icon=ft.Icons.DELETE, on_click=lambda e, cursante=cursante, agenda_id=qid.value: modificar_estado(e, cursante, agenda_id, "Borrar")
                                    ),
                                ])
                            )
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
    print(q1)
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
            ft.Button(content="Nueva Agenda", on_click=nueva_agenda, bgcolor=ft.Colors.BLUE, width=200),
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
					on_select_change=lambda e, id=int(agenda[0]): modificar_agenda(e, id),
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
    scroll=ft.ScrollMode.AUTO) if int(settings.log_privs) & settings.IS_SUPER == True else settings.state.pagina.show_dialog(ft.SnackBar(ft.Text("No tiene privilegios para acceder a esta opción")))

btn_borrar = ft.Button(content="Borrar", on_click=borrar_agenda, bgcolor=ft.Colors.RED, width=200)
btn_volver = ft.Button(content="Volver", on_click=mostrar_agendas, bgcolor=ft.Colors.BLUE, width=200)
btn_grabar = ft.Button(content="Grabar", on_click=grabar_agenda, bgcolor=ft.Colors.BLUE, width=200)

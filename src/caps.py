import flet as ft

import personas
import settings


def modificar_cap(e):
    q1 = f'SELECT tipocursante_id FROM bosquetaoista_cursante WHERE id = {e.control.cells[0].content.value}'
    settings.cursor.execute(q1)
    cap = settings.cursor.fetchone()
    nn = None
    for dd in settings.ddtipocursante.options:
        if (int(dd.key) > int(cap[0])):
            nn = int(dd.key) 
            break
    if (nn is None):
        nn = int(settings.ddtipocursante.options[0].key)
    q1  = f'UPDATE bosquetaoista_cursante SET tipocursante_id = {nn} where id = {e.control.cells[0].content.value}'
    settings.cursor.execute(q1)
    settings.mydb.commit()
    mostrar_caps(None)

def mostrar_caps(e):
    q1 = f'SELECT A.id, D.nombre, C.nombre, B.fecha, CONCAT(E.apellido, ", ", E.nombre), F.nombre FROM bosquetaoista_cursante A, bosquetaoista_agenda B, bosquetaoista_evento C, bosquetaoista_tipoevento D, bosquetaoista_persona E, bosquetaoista_tipocursante F WHERE A.persona_id = {personas.qid.value} AND B.id = A.agenda_id AND C.id = B.evento_id AND D.id = C.tipo_id AND E.id = B.orador_id AND F.id = A.tipocursante_id ORDER BY B.fecha'
    settings.cursor.execute(q1)
    caps = settings.cursor.fetchall()

    settings.contenido.content = ft.Column([
        ft.Divider(),
        ft.Row([
            ft.Text('CURSOS/ACTIVIDADES/PRACTICAS', size=24),
            btn_volver_persona, 

        ]),
        ft.DataTable(
            columns=[
                ft.DataColumn(label="ID", visible=False),
                ft.DataColumn(label="Tipo"),
                ft.DataColumn(label="Nombre"),
                ft.DataColumn(label="Fecha"),
                ft.DataColumn(label="Orador"),
                ft.DataColumn(label="Estado"),
            ],
            rows=[
                ft.DataRow(
                    on_select_change=lambda e: modificar_cap(e),
                    cells=[
                        ft.DataCell(ft.Text(cap[0]), visible=False),
                        ft.DataCell(ft.Text(cap[1])),
                        ft.DataCell(ft.Text(cap[2])),
                        ft.DataCell(ft.Text(cap[3].strftime('%d-%m-%Y'))),
                        ft.DataCell(ft.Text(cap[4])),
                        ft.DataCell(ft.Text(cap[5]), show_edit_icon=True),
                    ]
                ) for cap in caps
            ]
        ),
    ])

def volver_persona():
    personas.neomod_persona(personas.qid.value)

btn_volver_persona = ft.Button(content="Volver", on_click=volver_persona, bgcolor=ft.Colors.BLUE, width=180)

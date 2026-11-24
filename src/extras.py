import flet as ft

import personas
import settings

qextra_id = ft.TextField(label="id", width=200, visible=False)
qextra_nombre_ro = ft.TextField(label="", width=200, read_only=True)
qextra_nombre = ft.TextField(label="", width=200)
qextra_comentario = ft.TextField(label="", width=600, max_lines=5)

def neomod_extra(e):
    try:
        q1 = f'SELECT id, comentario, persona_id, tipoextra_id FROM bosquetaoista_personaextra WHERE id = {e.control.cells[0].content.value}'
        settings.cursor.execute(q1)
        extra = settings.cursor.fetchone()
        qextra_id.value = extra[0]
        qextra_comentario.value = extra[1]
        qpersona_id = extra[2]
        qtipoextra_id = extra[3]
        settings.ddtipoextra.value = extra[3]
    except:
        qextra_id.value = 0
        qextra_comentario.value = None
    settings.contenido.content = ft.Column(
    [
        qextra_id, settings.ddtipoextra, qextra_comentario, 
        ft.Row([btn_volver_extra, btn_borrar_extra, btn_grabar_extra]),
    ]
    )

def borrar_extra(e):
    q1 = f'DELETE FROM bosquetaoista_personaextra WHERE id = {qextra_id.value}'
    try:
        settings.cursor.execute(q1)
        settings.mydb.commit()
    except:
        settings.state.pagina.show_dialog(ft.SnackBar(ft.Text('Error borrando Extra')))
    mostrar_extras(personas.qid.value)

def grabar_extra():
    if (int(qextra_id.value) == 0):
        q1 = f'INSERT INTO bosquetaoista_personaextra (comentario, persona_id, tipoextra_id) VALUES ("{qextra_comentario.value}", {personas.qid.value}, {settings.ddtipoextra.value})'
    else:
        q1 = f'UPDATE bosquetaoista_personaextra SET comentario = "{qextra_comentario.value}" WHERE id = {qextra_id.value}'
    settings.cursor.execute(q1)
    settings.mydb.commit()
    mostrar_extras(personas.qid.value)

def mostrar_extras(e):
    q1 = f'SELECT A.id, B.nombre, A.comentario FROM bosquetaoista_personaextra A, bosquetaoista_tipoextra B WHERE A.persona_id = {personas.qid.value} and B.id = A.tipoextra_id ORDER BY B.nombre'
    settings.cursor.execute(q1)
    extras = settings.cursor.fetchall()

    settings.contenido.content = ft.Column([
        ft.Divider(),
        ft.Row([
            ft.Text('EXTRAS', size=24),
            btn_volver_persona, btn_nuevo_extra,
        ]),
        ft.DataTable(
            columns=[
                ft.DataColumn(label="ID", visible=False),
                ft.DataColumn(label="Tipo"),
                ft.DataColumn(label="Comentario"),
            ],
            rows=[
                ft.DataRow(
                    on_select_change=lambda e: neomod_extra(e),
                    cells=[
                        ft.DataCell(ft.Text(extra[0]), visible=False),
                        ft.DataCell(ft.Text(extra[1])),
                        ft.DataCell(ft.Text(extra[2]), show_edit_icon=True),
                    ]
                ) for extra in extras
            ]
        ),
        ft.Divider(),
    ])

def volver_persona():
    personas.neomod_persona(personas.qid.value)

btn_nuevo_extra = ft.Button(content="Nuevo Extra", on_click=neomod_extra, bgcolor=ft.Colors.BLUE, width=180)
btn_grabar_extra = ft.Button(content="Grabar", on_click=grabar_extra, bgcolor=ft.Colors.BLUE, width=180)
btn_borrar_extra = ft.Button(content="Borrar", on_click=borrar_extra, bgcolor=ft.Colors.RED, width=180)
btn_volver_extra = ft.Button(content="Volver", on_click=mostrar_extras, bgcolor=ft.Colors.BLUE, width=180)
btn_volver_persona = ft.Button(content="Volver", on_click=volver_persona, bgcolor=ft.Colors.BLUE, width=180)

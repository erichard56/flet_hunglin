import flet as ft
import flet_datatable2 as ftd
import hashlib

import settings

qid = ft.TextField(label="id", width=200, visible=False)
qorden = ft.TextField(label="", width=100)
qnombre = ft.TextField(label="", width=300)
qapellido = ft.TextField(label="", width=250)

qusuario = ft.TextField(label="", width=200)
qdireccion = ft.TextField(label="", width=300)
qlocalidad = ft.TextField(label="", width=200)
qcodigo_postal = ft.TextField(label="", width=100)
qemail = ft.TextField(label="", width=300)
qfechanacimiento = ft.TextField(label="", width=200)
qfechaingreso = ft.TextField(label="", width=200)
qfechaegreso = ft.TextField(label="", width=200)
qcelular = ft.TextField(label="", width=200)
qnrodoc = ft.TextField(label="", width=200)
qcasa_practica_id = ft.TextField(label="", width=200)
qgrado_id = ft.TextField(label="", width=200)
qresponsable_casa_id = ft.TextField(label="", width=200)
qtipodoc_id = ft.TextField(label="", width=200)
qestado_id = ft.TextField(label="", width=200)
qfoto = ft.TextField(label="", width=200)
qcertificado = ft.TextField(label="", width=200)
qclave = ft.TextField(label="", width=200, password=True, can_reveal_password=True)
qverif = ft.TextField(label="", width=200, password=True, can_reveal_password=True)
qis_superuser = ft.TextField(label="", width=200)
qis_staff = ft.TextField(label="", width=200)

# funciones necesarias para cargar las fotos y los certificados
async def handle_foto_pick(e: ft.Event[ft.Button]):
    settings.state.file_picker = ft.FilePicker()
    files = await settings.state.file_picker.pick_files(allow_multiple=False)
    try:
        file = files[0]
        await settings.state.file_picker.upload(
            files=[
                ft.FilePickerUploadFile(
                    name=file.name,
                    upload_url=settings.state.pagina.get_upload_url(f"fotos/{file.name}", 600),
                )
            ]
        )
        qfoto.value = f"fotos/{file.name}"
    except:
        pass

async def handle_cert_pick(e: ft.Event[ft.Button]):
    settings.state.file_picker = ft.FilePicker()
    files = await settings.state.file_picker.pick_files(allow_multiple=False)
    try:
        file = files[0]
        await settings.state.file_picker.upload(
            files=[
                ft.FilePickerUploadFile(
                    name=file.name,
                    upload_url=settings.state.pagina.get_upload_url(f"certificados/{file.name}", 600),
                )
            ]
        )
        qcertificado.value = f"certificados/{file.name}"
    except:
        pass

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
    settings.cursor.execute(q1)
    settings.mydb.commit()
    modificar_persona(qid.value)

def grabar_extra():
    if (int(qextra_id.value) == 0):
        q1 = f'INSERT INTO bosquetaoista_personaextra (comentario, persona_id, tipoextra_id) VALUES ("{qextra_comentario.value}", {qid.value}, {settings.ddtipoextra.value})'
    else:
        q1 = f'UPDATE bosquetaoista_personaextra SET comentario = "{qextra_comentario.value}" WHERE id = {qextra_id.value}'
    settings.cursor.execute(q1)
    settings.mydb.commit()
    modificar_persona(qid.value)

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
    modificar_persona(None, qid.value)

def grabar_persona():
    # Chequeo de datos necesarios
    faltantes = []
    if (len(qnombre.value) == 0):
        faltantes.append('Nombre')
    if (len(qapellido.value) == 0):
        faltantes.append('Apellido')
    if (qfechanacimiento.value):
        q = settings.convert_fecha(qfechanacimiento.value)
        if (q is None):
            faltantes.append('Error en Fecha de Nacimiento')
    if (qfechaingreso.value is None):
        faltantes.append('Fecha de Ingreso')
    else:
        q = settings.convert_fecha(qfechaingreso.value)
        if (q is None):
            faltantes.append('Error en Fecha de Ingreso')
    if (qfechaegreso.value):
        q = settings.convert_fecha(qfechaegreso.value)
        if (q is None):
            faltantes.append('Error en Fecha de Egreso')
    if (settings.ddcasapractica.value == 0):
        faltantes.append('Casa de Práctica')
    if (settings.ddgrado.value == 0):
        faltantes.append('Grado')
    if (len(faltantes) > 0):
        settings.state.pagina.show_dialog(ft.SnackBar(ft.Text('Faltantes: ' + ', '.join(faltantes))))
        modificar_persona(qid.value)
    else:
        pass

    if (qid.value == 0):
        q1 = f'SELECT MAX(orden) FROM bosquetaoista_persona'
        settings.cursor.execute(q1)
        nuevoorden = int(settings.cursor.fetchone()[0]) + 1
        q1 = f'INSERT INTO bosquetaoista_persona (orden, nombre, apellido, usuario, direccion, localidad, codigo_postal, email, fechanacimiento, fechaingreso, fechaegreso, celular, nrodoc, casa_practica_id, grado_id, responsable_casa_id, tipodoc_id, estado_id, foto, certificado, clave, is_superuser, is_staff) VALUES ({nuevoorden}, "{qnombre.value}", "{qapellido.value}", "{qusuario.value}", "{qdireccion.value}", "{qlocalidad.value}", "{qcodigo_postal.value}", "{qemail.value}", '
        qfechanacimiento.value = settings.convert_fecha(qfechanacimiento.value)
        q1 += f'"{qfechanacimiento.value}", ' if qfechanacimiento is not None else f'Null, '
        qfechaingreso.value = settings.convert_fecha(qfechaingreso.value)
        q1 += f'"{qfechaingreso.value}", ' if qfechaingreso.value is not None else  f'Null, '
        qfechaegreso.value = settings.convert_fecha(qfechaegreso.value)
        q1 += f'"{qfechaegreso.value}", ' if qfechaegreso.value is not None else f'Null, '
        q1 += f'"{qcelular.value}", {qnrodoc.value}, {settings.ddcasapractica.value}, {settings.ddgrado.value}, '
        q1 += f'{settings.ddresponsable_casa.value}, ' if int(settings.ddresponsable_casa.value) > 0 else f'Null, '
        q1 += f'{settings.ddtipodoc.value}, {settings.ddestado.value}, "{qfoto.value}", "{qcertificado.value}", "{qclave.value}", {settings.ddSuper.value}, {settings.ddStaff.value})'
    else:
        q1 = f'UPDATE bosquetaoista_persona SET orden = {qorden.value}, nombre = "{qnombre.value}", apellido = "{qapellido.value}", usuario = "{qusuario.value}", direccion  = "{qdireccion.value}", localidad = "{qlocalidad.value}", codigo_postal = "{qcodigo_postal.value}",  email = "{qemail.value}", '
        qfechanacimiento.value = settings.convert_fecha(qfechanacimiento.value)
        q1 += f'fechanacimiento = "{qfechanacimiento.value}", ' if qfechanacimiento.value is not None else f'fechanacimiento = Null, '
        qfechaingreso.value = settings.convert_fecha(qfechaingreso.value) if qfechaingreso.value is not None else f'fechaingreso = Null, '
        qfechaegreso.value = settings.convert_fecha(qfechaegreso.value) if (qfechaegreso.value) is not None else f'fechaegreso = Null, '
        q1 += f'celular = "{qcelular.value}", nrodoc = {qnrodoc.value}, casa_practica_id = {settings.ddcasapractica.value}, grado_id = {settings.ddgrado.value}, '
        q1 += f'responsable_casa_id = {settings.ddresponsablecasa.value}, ' if int(settings.ddresponsablecasa.value) > 0 else f'responsable_casa_id = Null, '
        q1 += f'tipodoc_id = {settings.ddtipodoc.value}, estado_id = {settings.ddestado.value}, foto = "{qfoto.value}", certificado = "{qcertificado.value}", '
        if (qclave.value is not None and qclave.value == qverif.value):
            clave2 = hashlib.md5(qclave.value.encode()).hexdigest()
            q1 += f'clave = "{clave2}", '
        q1 += f'is_superuser = {settings.ddSuper.value}, is_staff = {settings.ddStaff.value} WHERE id = {qid.value}'
    settings.cursor.execute(q1)
    settings.mydb.commit()
    mostrar_personas()

def nueva_persona(e):
    neomod_persona(0)

def modificar_persona(e, id):
    neomod_persona(id)

def modificar_persona_btn(e):
    neomod_persona(e.control.cells[0].content.value)

def neomod_persona(id):
    if (int(id) > 0):
        q1 = f'SELECT id, orden, nombre, apellido, usuario, direccion, localidad, codigo_postal, email, fechanacimiento, fechaingreso, fechaegreso, celular, nrodoc, casa_practica_id, grado_id, responsable_casa_id, tipodoc_id, estado_id, foto, certificado, clave, is_superuser, is_staff FROM bosquetaoista_persona WHERE id = {id}'
        settings.cursor.execute(q1)
        persona = settings.cursor.fetchone()
        qid.value = persona[0]
        qorden.value = persona[1]
        qnombre.value = persona[2]
        qapellido.value = persona[3]
        qusuario.value = persona[4]
        qdireccion.value = persona[5]
        qlocalidad.value = persona[6]
        qcodigo_postal.value = persona[7]
        qemail.value = persona[8]
        try:
            qfechanacimiento.value = persona[9].strftime('%d/%m/%Y')
        except:
            qfechanacimiento.value = ''
        try:
            qfechaingreso.value = persona[10].strftime('%d/%m/%Y')
        except:
            qfechaingreso.value = ''
        try:
            qfechaegreso.value = persona[11].strftime('%d/%m/%Y')
        except:
            qfechaegreso.value = ''
        qcelular.value = persona[12]
        qnrodoc.value = int(persona[13]) if persona[13] is not None else 0
        qcasa_practica_id.value = persona[14]
        settings.ddcasapractica.value = int(persona[14])
        qgrado_id.value = persona[15]
        settings.ddgrado.value = persona[15]
        qresponsable_casa_id.value = persona[16]
        settings.ddresponsablecasa.value = int(persona[16]) if persona[16] is not None else 0
        qtipodoc_id.value = persona[17]
        settings.ddtipodoc.value = persona[17]
        qestado_id.value = persona[18]
        settings.ddestado.value = persona[18]
        qfoto.value = persona[19]
        if (type(qfoto.value) != str or len(qfoto.value) == 0):
            qfoto.value = 'bosquetaoista/nophoto.jpg'
        qcertificado.value = persona[20]
        if (type(qcertificado.value) != str or len(qcertificado.value) == 0):
            qcertificado.value = 'bosquetaoista/nocert.jpg'
        qclave.value = ''
        qverif.value = ''
        qis_superuser.value = int(persona[22])
        settings.ddSuper.value = qis_superuser.value if type(qis_superuser.value) == int else 0
        qis_staff.value = int(persona[23])
        settings.ddStaff.value = qis_staff.value if type(qis_staff.value) == int else 0
    else:
        qid.value = 0
        qorden.value = 0
        qnombre.value = ''
        qapellido.value = ''
        qusuario.value = ''
        qdireccion.value = ''
        qlocalidad.value = ''
        qcodigo_postal.value = ''
        qemail.value = ''
        qfechanacimiento.value = ''
        qfechaingreso.value = ''
        qfechaegreso.value = ''
        qcelular.value = ''
        qnrodoc.value = 0
        qcasa_practica_id.value = 0
        settings.ddcasapractica.value = 0
        qgrado_id.value = 0
        settings.ddgrado.value = 0
        qresponsable_casa_id.value = 0
        settings.ddresponsablecasa.value = 0
        qtipodoc_id.value = 0
        settings.ddtipodoc.value = settings.ddtipodoc.options[0].key
        qestado_id.value = 0
        settings.ddestado.value = settings.ddestado.options[0].key
        qfoto.value = 'bosquetaoista/nophoto.jpg'
        qcertificado.value = 'bosquetaoista/nocert.jpg'
        qclave.value = ''
        qverif.value = ''
        qis_superuser.value = 0
        settings.ddSuper.value = 0
        qis_staff.value = 0
        settings.ddStaff.value = 0

    q1 = f'SELECT A.id, D.nombre, C.nombre, B.fecha, CONCAT(E.apellido, ", ", E.nombre), F.nombre FROM bosquetaoista_cursante A, bosquetaoista_agenda B, bosquetaoista_evento C, bosquetaoista_tipoevento D, bosquetaoista_persona E, bosquetaoista_tipocursante F WHERE A.persona_id = {qid.value} AND B.id = A.agenda_id AND C.id = B.evento_id AND D.id = C.tipo_id AND E.id = B.orador_id AND F.id = A.tipocursante_id ORDER BY B.fecha'
    settings.cursor.execute(q1)
    caps = settings.cursor.fetchall()

    q1 = f'SELECT A.id, B.nombre, A.comentario FROM bosquetaoista_personaextra A, bosquetaoista_tipoextra B WHERE A.persona_id = {qid.value} and B.id = A.tipoextra_id ORDER BY B.nombre'

    settings.cursor.execute(q1)
    extras = settings.cursor.fetchall()

    settings.contenido.content = ft.Column([
        ft.Row([
            ft.Text('DATOS', size=24),
            btn_volver, btn_grabar_persona],
        ),
        ft.DataTable(
            heading_row_height = 0,
            column_spacing=10,
            columns=[
                ft.DataColumn(label=""),
                ft.DataColumn(label=""),
                ft.DataColumn(label=""),
                ft.DataColumn(label=""),
            ],
            rows=[
                ft.DataRow(cells=[
                    ft.DataCell(ft.Text('Estado:')),
                    ft.DataCell(settings.ddestado),
                    ft.DataCell(ft.Text('Orden:')),
                    ft.DataCell(qorden),
                ]),
                ft.DataRow(cells=[
                    ft.DataCell(ft.Text('Apellido:')),
                    ft.DataCell(qapellido),
                    ft.DataCell(ft.Text('Nombre:')),
                    ft.DataCell(qnombre),
                ]),
                ft.DataRow(cells=[
                    ft.DataCell(ft.Text('Grado:')),
                    ft.DataCell(settings.ddgrado),
                    ft.DataCell(ft.Text('Casa de Práctica:')),
                    ft.DataCell(settings.ddcasapractica),
                ]),
                ft.DataRow(cells=[
                    ft.DataCell(ft.Text('Responsable Casa:')),
                    ft.DataCell(settings.ddresponsablecasa),
                    ft.DataCell(ft.Text('')),
                    ft.DataCell(ft.Text('')),
                ]),
                ft.DataRow(cells=[
                    ft.DataCell(ft.Text('Direccion:')),
                    ft.DataCell(qdireccion),
                    ft.DataCell(ft.Text('Localidad:')),
                    ft.DataCell(qlocalidad),
                ]),
                ft.DataRow(cells=[
                    ft.DataCell(ft.Text('Código Postal:')),
                    ft.DataCell(qcodigo_postal),
                    ft.DataCell(ft.Text('Email:')),
                    ft.DataCell(qemail),
                ]),
                ft.DataRow(cells=[
                    ft.DataCell(ft.Text('Fecha Nacimiento:')),
                   ft.DataCell(qfechanacimiento),
                    ft.DataCell(ft.Text('Fecha Ingreso:')),
                    ft.DataCell(qfechaingreso),
                ]),
                ft.DataRow(cells=[
                    ft.DataCell(ft.Text('Fecha Egreso:')),
                    ft.DataCell(qfechaegreso),
                    ft.DataCell(ft.Text('Número de Celular:')),
                    ft.DataCell(qcelular),
                ]),
                ft.DataRow(cells=[
                    ft.DataCell(ft.Text('Tipo de Documento:')),
                    ft.DataCell(settings.ddtipodoc),
                    ft.DataCell(ft.Text('Número de Documento:')),
                    ft.DataCell(qnrodoc),
                ]),
                ft.DataRow(cells=[
                    ft.DataCell(ft.Text('Foto:')),
                    ft.DataCell(ft.Image(src='Images/' + qfoto.value)),
                    ft.DataCell(
                        ft.Button(
                            content="Seleccionar Foto", icon=ft.Icons.FOLDER_OPEN, on_click=handle_foto_pick,
                        )
                    ),
                    ft.DataCell(ft.Text(qfoto.value)),
                ]),

                ft.DataRow(cells=[
                    ft.DataCell(ft.Text('Certificado:')),
                    ft.DataCell(ft.Image(src='Images/' + qcertificado.value)),
                    ft.DataCell(
                        ft.Button(
                            content="Seleccionar Certificado", icon=ft.Icons.FOLDER_OPEN, on_click=handle_cert_pick,
                        )
                    ),
                    ft.DataCell(ft.Text(qcertificado.value)),
                ]),
                ft.DataRow(cells=[
                    ft.DataCell(ft.Text('Usuario:')),
                    ft.DataCell(qusuario) if settings.log_is_superuser == 1 else ft.DataCell(ft.Text(qusuario.value)),
                    ft.DataCell(settings.ddSuper) if settings.log_is_superuser == 1 else ft.DataCell(ft.Text('Superuser ' + str(settings.ddSuper.value))),
                    ft.DataCell(settings.ddStaff) if settings.log_is_superuser == 1 else ft.DataCell(ft.Text('Staff ' +  str(settings.ddStaff.value))),
                ]),
                ft.DataRow(cells=[
                    ft.DataCell(ft.Text('Clave:')),
                    ft.DataCell(qclave) if settings.log_is_superuser == 1 else ft.DataCell(ft.Text('')),
                    ft.DataCell(ft.Text('Verificacion:')) ,
                    ft.DataCell(qverif) if settings.log_is_superuser == 1 else ft.DataCell(ft.Text('')),
                ]),
            ]
        ),
        ft.Divider(),
        ft.Row([
            ft.Text('EXTRAS', size=24),
            btn_nuevo_extra if qid.value != 0 else ft.Text(''),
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
        ft.Row([
            ft.Text('CURSOS/ACTIVIDADES/PRACTICAS', size=24),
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
        ft.Divider(),
    ], scroll = ft.ScrollMode.AUTO
    ) 


def mostrar_personas():
    if (settings.log_is_superuser == 1):
        q1 = f'SELECT A.id, A.orden, B.nombre, CONCAT("Images/", A.foto), CONCAT(A.apellido, ", ", A.nombre), C.nombre, D.nombre FROM bosquetaoista_persona A, bosquetaoista_tipoestado B, bosquetaoista_grado C, bosquetaoista_casa D WHERE B.id = A.estado_id and C.id = A.grado_id and D.id = A.casa_practica_id'
        if (int(settings.ddestadoTodos.value) > 0):
            q1 += f' AND A.estado_id = {settings.ddestadoTodos.value}'
        if (int(settings.ddcasaTodos.value) > 0):
            q1 += f' AND A.casa_practica_id = {settings.ddcasaTodos.value}'
        if (int(settings.ddgradoTodos.value) > 0):
            q1 += f' AND A.grado_id = {settings.ddgradoTodos.value}'
        if (len(qbuscar.value) > 0):
            q1 += f' AND (A.nombre like "%{qbuscar.value}%" OR A.apellido like "%{qbuscar.value}%")'
        q1 += f' ORDER BY orden'
    elif (settings.log_is_staff == 1):
        if (len(qbuscar.value) == 0):
            q1 = f'SELECT A.id, A.orden, B.nombre, CONCAT("Images/", A.foto), CONCAT(A.apellido, ", ", A.nombre), C.nombre, D.nombre FROM bosquetaoista_persona A, bosquetaoista_tipoestado B, bosquetaoista_grado C, bosquetaoista_casa D WHERE A.id = {settings.log_id.value} AND B.id = A.estado_id and C.id = A.grado_id and D.id = A.casa_practica_id'
            q1 += f' UNION'
        else:
            q1 = ''
        q1 += f' SELECT A.id, A.orden, B.nombre, CONCAT("Images/", A.foto), CONCAT(A.apellido, ", ", A.nombre), C.nombre, D.nombre FROM bosquetaoista_persona A, bosquetaoista_tipoestado B, bosquetaoista_grado C, bosquetaoista_casa D WHERE B.id = A.estado_id and C.id = A.grado_id AND D.id = A.casa_practica_id AND A.casa_practica_id in (SELECT responsable_casa_id FROM bosquetaoista_persona WHERE id = {settings.log_id.value})'
        if (int(settings.ddestadoTodos.value) > 0):
            q1 += f' AND A.estado_id = {settings.ddestadoTodos.value}'
        if (int(settings.ddcasaTodos.value) > 0):
            q1 += f' AND A.casa_practica_id = {settings.ddcasaTodos.value}'
        if (int(settings.ddgradoTodos.value) > 0):
            q1 += f' AND A.grado_id = {settings.ddgradoTodos.value}'
        if (len(qbuscar.value) > 0):
            q1 += f' AND (A.nombre like "%{qbuscar.value}%" OR A.apellido like "%{qbuscar.value}%")'
        q1 += f' ORDER BY orden'
    else:
        settings.state.pagina.show_dialog(ft.SnackBar(ft.Text("No tiene privilegios para acceder a esta opción")))
        return
    settings.cursor.execute(q1)
    personas = settings.cursor.fetchall()
    settings.contenido.content = ft.Column(
    [
        ft.Row([
            ft.Button(content="Nueva Persona", on_click=nueva_persona, bgcolor=ft.Colors.BLUE, width=180),
        ]),
        ft.Row([
            qbuscar,
            settings.ddestadoTodos,
            settings.ddgradoTodos,
            settings.ddcasaTodos,
        ]),
        ftd.DataTable2(
            column_spacing=5,
            columns=[
                ftd.DataColumn2(label="ID", visible=False),
                ftd.DataColumn2(label="Orden"),
                ftd.DataColumn2(label="Estado"),
                ftd.DataColumn2(label="Foto"),
                ftd.DataColumn2(label="Apellido y Nombre"),
                ftd.DataColumn2(label="Grado"),
                ftd.DataColumn2(label="Casa Práctica"),
            ],
            rows=[
                ftd.DataRow2(
					on_select_change=lambda e, id=int(persona[0]): modificar_persona(e, id),
                    cells=[
                        ft.DataCell(ft.Text(persona[0]), visible=False),
                        ft.DataCell(ft.Text(persona[1])),
						ft.DataCell(ft.Text(persona[2])),
                        ft.DataCell(ft.Image(src=persona[3], width=100)),
                        ft.DataCell(ft.Text(persona[4])),
                        ft.DataCell(ft.Text(persona[5])),
                        ft.DataCell(ft.Text(persona[6]), show_edit_icon=True),
                    ]
                ) for persona in personas
            ]
        ) 
    ], scroll=ft.ScrollMode.AUTO) if settings.log_is_superuser == 1 else settings.state.pagina.show_dialog(ft.SnackBar(ft.Text("No tiene privilegios para acceder a esta opción")))


settings.ddestadoTodos.on_select = mostrar_personas
settings.ddgradoTodos.on_select = mostrar_personas
settings.ddcasaTodos.on_select = mostrar_personas

qbuscar = ft.TextField(label="Buscar", width=200, on_submit=mostrar_personas)
btn_volver = ft.Button(content="Volver", on_click=mostrar_personas, bgcolor=ft.Colors.BLUE, width=180)
btn_nueva_persona = ft.Button(content="Nueva Persona", on_click=nueva_persona, bgcolor=ft.Colors.BLUE, width=180)
btn_grabar_persona = ft.Button(content="Grabar", on_click=grabar_persona, bgcolor=ft.Colors.BLUE, width=180)

btn_nuevo_extra = ft.Button(content="Nuevo Extra", on_click=neomod_extra, bgcolor=ft.Colors.BLUE, width=180)
btn_grabar_extra = ft.Button(content="Grabar", on_click=grabar_extra, bgcolor=ft.Colors.BLUE, width=180)
btn_volver_extra = ft.Button(content="Volver", on_click=modificar_persona_btn, bgcolor=ft.Colors.BLUE, width=180)
btn_borrar_extra = ft.Button(content="Borrar", on_click=borrar_extra, bgcolor=ft.Colors.RED, width=180)


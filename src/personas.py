import flet as ft
import flet_datatable2 as ftd
import hashlib

import caps
import extras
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
qprivs = ft.TextField(label="", width=200)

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
    if (len(qclave.value) > 0):
        if (qclave.value != qverif.value):
            faltantes.append('Falla Verificación')

    print(faltantes)
    if (len(faltantes) > 0):
        settings.state.pagina.show_dialog(ft.SnackBar(ft.Text('Faltantes: ' + ', '.join(faltantes))))
        neomod_persona(int(qid.value))
    else:
        pass

    qprivs.value = 0
    qprivs.value += settings.IS_SUPER if qsuper.value == True else 0
    qprivs.value += settings.IS_STAFF if qstaff.value == True else 0
    qprivs.value += settings.IS_LIBROS if qlibro.value == True else 0 
    if (qid.value == 0):
        q1 = f'SELECT MAX(orden) FROM bosquetaoista_persona'
        settings.cursor.execute(q1)
        nuevoorden = int(settings.cursor.fetchone()[0]) + 1
        q1 = f'INSERT INTO bosquetaoista_persona (orden, nombre, apellido, usuario, direccion, localidad, codigo_postal, email, fechanacimiento, fechaingreso, fechaegreso, celular, nrodoc, casa_practica_id, grado_id, responsable_casa_id, tipodoc_id, estado_id, foto, certificado, clave, privs) VALUES ({nuevoorden}, "{qnombre.value}", "{qapellido.value}", "{qusuario.value}", "{qdireccion.value}", "{qlocalidad.value}", "{qcodigo_postal.value}", "{qemail.value}", '
        qfechanacimiento.value = settings.convert_fecha(qfechanacimiento.value)
        q1 += f'"{qfechanacimiento.value}", ' if qfechanacimiento.value is not None else f'Null, '
        qfechaingreso.value = settings.convert_fecha(qfechaingreso.value)
        q1 += f'"{qfechaingreso.value}", ' if qfechaingreso.value is not None else  f'Null, '
        qfechaegreso.value = settings.convert_fecha(qfechaegreso.value)
        q1 += f'"{qfechaegreso.value}", ' if qfechaegreso.value is not None else f'Null, '
        q1 += f'"{qcelular.value}", {qnrodoc.value}, {settings.ddcasapractica.value}, {settings.ddgrado.value}, '
        q1 += f'{settings.ddresponsable_casa.value}, ' if int(settings.ddresponsablecasa.value) > 0 else f'Null, '
        q1 += f'{settings.ddtipodoc.value}, {settings.ddestado.value}, "{qfoto.value}", "{qcertificado.value}", "{qclave.value}", {qprivs.value})'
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
        q1 += f'privs = {qprivs.value} WHERE id = {qid.value}'
    settings.cursor.execute(q1)
    settings.mydb.commit()
    mostrar_personas()

def nueva_persona(e):
    neomod_persona(0)

def modificar_persona(e, id):
    neomod_persona(id)

def modificar_persona_btn(e):
    neomod_persona(e.control.cells[0].content.value)

qsuper = ft.Checkbox(label='Super')
qstaff = ft.Checkbox(label='Staff')
qlibro = ft.Checkbox(label='Libros')

def neomod_persona(id):
    if (int(id) > 0):
        q1 = f'SELECT id, orden, nombre, apellido, usuario, direccion, localidad, codigo_postal, email, fechanacimiento, fechaingreso, fechaegreso, celular, nrodoc, casa_practica_id, grado_id, responsable_casa_id, tipodoc_id, estado_id, foto, certificado, clave, privs FROM bosquetaoista_persona WHERE id = {id}'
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
        qprivs.value = persona[22]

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
        qprivs.value = 0

    qsuper.value = True if qprivs.value & settings.IS_SUPER else False
    qstaff.value = True if qprivs.value & settings.IS_STAFF else False
    qlibro.value = True if qprivs.value & settings.IS_LIBROS else False

    qsuper.disabled = False if settings.log_privs & settings.IS_SUPER else True
    qstaff.disabled = False if settings.log_privs & settings.IS_SUPER else True
    qlibro.disabled = False if settings.log_privs & settings.IS_SUPER else True


    settings.contenido.content = ft.Column([
        ft.Row([
            ft.Text('DATOS', size=24),
            btn_volver, btn_grabar_persona, btn_mostrar_extras, btn_mostrar_caps],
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
                ft.DataRow(
                    cells=[
                    ft.DataCell(ft.Text('Usuario:')),
                    ft.DataCell(qusuario) if settings.log_privs & settings.IS_SUPER == settings.IS_SUPER else ft.DataCell(ft.Text(qusuario.value)),

                    ft.DataCell(ft.Text('Privilegios')),
                    ft.DataCell(ft.Row([
                        qsuper, qstaff, qlibro
                    ]),
                    )
                ]),
                ft.DataRow(cells=[
                    ft.DataCell(ft.Text('Clave:')),
                    ft.DataCell(qclave) if int(settings.log_privs) & settings.IS_SUPER == True else ft.DataCell(ft.Text('')),
                    ft.DataCell(ft.Text('Verificacion:')) ,
                    ft.DataCell(qverif) if int(settings.log_privs) & settings.IS_SUPER == True else ft.DataCell(ft.Text('')),
                ]),
            ]
        ),
        ft.Divider(),
    ], scroll = ft.ScrollMode.AUTO
    ) 

def mostrar_personas():
    if (int(settings.log_privs) & settings.IS_SUPER == settings.IS_SUPER):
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
    elif (int(settings.log_privs) & settings.IS_STAFF == settings.IS_STAFF):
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
    ], scroll=ft.ScrollMode.AUTO)

settings.ddestadoTodos.on_select = mostrar_personas
settings.ddgradoTodos.on_select = mostrar_personas
settings.ddcasaTodos.on_select = mostrar_personas

qbuscar = ft.TextField(label="Buscar", width=200, on_submit=mostrar_personas)
btn_volver = ft.Button(content="Volver", on_click=mostrar_personas, bgcolor=ft.Colors.BLUE, width=180)
btn_nueva_persona = ft.Button(content="Nueva Persona", on_click=nueva_persona, bgcolor=ft.Colors.BLUE, width=180)
btn_grabar_persona = ft.Button(content="Grabar", on_click=grabar_persona, bgcolor=ft.Colors.BLUE, width=180)

btn_mostrar_extras = ft.Button(content="Extras", on_click=extras.mostrar_extras, bgcolor=ft.Colors.BLUE, width=180)
btn_mostrar_caps = ft.Button(content="Cursos/Actividades/Practicas", on_click=caps.mostrar_caps, bgcolor=ft.Colors.BLUE, width=180)

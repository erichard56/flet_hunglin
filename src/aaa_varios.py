import flet as ft


import settings
import login
import personas
import tipoextras
import tipoeventos
import grados
import casas


from io import BytesIO
import base64
import ssl
from datetime import date
import os
import shutil
# Globally disable SSL certificate verification
ssl._create_default_https_context = ssl._create_unverified_context

os.environ["FLET_SECRET_KEY"] = "tu_clave_secreta_segura"


def main(page: ft.page):
    page.title = "HUNGLIN"
    page.window.width = 1000
    page.window.height = 700
    page.padding = 20


####
    def handle_result(e: ft.FilePickerResultEvent):
        if (len(e.files) > 0):
            with open(e.files[0].path, "rb") as fp:
                img = fp.read()
            if (len(img) < 2 * 1024 * 1024):
                q1 = f'DELETE FROM mstocks_imagenes WHERE id_item = {qid.value}'
                cursor.execute(q1)
                q1 = f'INSERT INTO mstocks_imagenes (id_item, imagen) VALUES (%s, %s)'
                cursor.execute(q1, (qid.value, img))
            else:
                page.show_dialog(ft.SnackBar(ft.Text(f"El tamaño de archivo es excesivo ({len(img)})")))
            settings.mostrar_personas()

    file_picker = ft.FilePicker(on_result=handle_result)
    
#     page.services.append(file_picker)

####



    # Zona donde se mostrará cada sección


    # Zona de Usuarios
    qid = ft.TextField(label='ID', width=300, visible=False)
    qusername = ft.TextField(label="Usuario", width=300)
    qname = ft.TextField(label="Nombre", width=300)
    qemail = ft.TextField(label="Email", width=300)
    qrole = ft.Dropdown(
        width=300,
        label='Rol',
        options=[
            ft.DropdownOption(key="1", text="Administrador"),
            ft.DropdownOption(key="2", text="General Supervisor"),
            ft.DropdownOption(key="4", text=" Supervisor"),
        ],
    )

    def mostrar_usuarios(e=None):
        q1 = f'SELECT *, CASE WHEN role = 1 THEN "Administrador" WHEN role = 2 THEN "Supervisor General" WHEN role = 4 THEN "Supervisor" ELSE "No catalogado" END FROM mstocks_users ORDER BY name'
        settings.cursor.execute(q1)
        usuarios = cursor.fetchall()

        contenido.content = ft.Column(
        [
            ft.Button(content="Nuevo Usuario", on_click=nuevo_usuario, bgcolor=ft.Colors.BLUE, width=200),
            ft.DataTable(
                columns=[
                    ft.DataColumn(label="ID", visible=False),
                    ft.DataColumn(label="Usuario"),
                    ft.DataColumn(label="Nombre"),
                    ft.DataColumn(label="Email"),
                    ft.DataColumn(label="Rol"),
                ],
                rows=[
                    ft.DataRow(
                        on_select_change=lambda e: mod_usuario(e),
                        cells=[
                            ft.DataCell(ft.Text(usr[0]), visible=False),
                            ft.DataCell(ft.Text(usr[1])),
                            ft.DataCell(ft.Text(usr[3])),
                            ft.DataCell(ft.Text(usr[4])),
                            ft.DataCell(ft.Text(usr[7]), show_edit_icon=True),
                        ]
                    ) for usr in usuarios
                ]
            ) 
        ],
        scroll=ft.ScrollMode.AUTO) if usuario.value != '' else page.show_dialog(ft.SnackBar(ft.Text(f"Debe Ingresar primero")))
        page.update()

    qpassword = ft.TextField(label="Clave", password=True, width=300, can_reveal_password=True)
    qpassword_conf = ft.TextField(label="Confirmacion", password=True, width=300, can_reveal_password=True)

    def fnc_cancelar_usr():
        mostrar_usuarios()

    def fnc_grabar_usr():
        if (len(qusername.value) > 0 and len(qname.value) > 0 and len(qemail.value) > 0):
            if (qpassword.value == qpassword_conf.value):
                q1 = f'UPDATE mstocks_users SET username = "{qusername.value}", name = "{qname.value}", email = "{qemail.value}", role = "{qrole.value}"'
                if (len(qpassword.value) > 0):
                    res = hashlib.md5(qpassword.value.encode())
                    clave = res.hexdigest()
                    q1 += f', password = "{clave}"'
                q1 += f' WHERE id = "{qid.value}"'
                cursor.execute(q1)
                mostrar_usuarios()
            else:
                page.show_dialog(ft.SnackBar(ft.Text(f"Las claves son distintas")))
        else:
            page.show_dialog(ft.SnackBar(ft.Text(f"Todos los campos deben estar con datos")))

    def fnc_grabar_nuevo_usr():
        if (len(qusername.value) > 0 and len(qname.value) > 0 and len(qemail.value) > 0 and len(qpassword.value) > 0):
            if (qpassword.value == qpassword_conf.value):
                res = hashlib.md5(qpassword.value.encode())
                clave = res.hexdigest()
                q1 = f'INSERT INTO mstocks_users (username, name, email, role, password) VALUES ("{qusername.value}", "{qname.value}", "{qemail.value}", "{qrole.value}", "{clave}")'
                page.show_dialog(ft.SnackBar(ft.Text(f"fnc_grabar_nuevo_usr {q1}")))
                cursor.execute(q1)
                mostrar_usuarios()
            else:
                page.show_dialog(ft.SnackBar(ft.Text(f"Las claves son distintas")))
        else:
            page.show_dialog(ft.SnackBar(ft.Text(f"Todos los campos deben estar con datos")))

    btn_cancelar_usr = ft.Button(content="Cancelar", on_click=fnc_cancelar_usr, bgcolor=ft.Colors.BLUE, width=140)
    btn_grabar_usr = ft.Button(content="Grabar", on_click=fnc_grabar_usr, bgcolor=ft.Colors.BLUE, width=140)
    btn_grabar_nuevo_usr = ft.Button(content="Grabar", on_click=fnc_grabar_nuevo_usr, bgcolor=ft.Colors.BLUE, width=140)
    
    def mod_usuario(e):
        q1 = f'SELECT * FROM mstocks_users WHERE id = {e.control.cells[0].content.value}'
        cursor.execute(q1)
        usr = cursor.fetchone()
        qid.value = usr[0]
        qusername.value = usr[1]
        qname.value = usr[3]
        qemail.value = usr[4]
        qrole.value = usr[5]
        qpassword.value = ''
        qpassword_conf.value = ''
        contenido.content = ft.Column(        
            [
                ft.Text('Modificacion de un usuario', size=28, weight=ft.FontWeight.BOLD),
                qid, qusername, qname, qemail, qrole, 
                ft.Divider(height=20, color=ft.Colors.BLUE),
                ft.Row([qpassword, qpassword_conf]), 
                ft.Text('En blanco si no desea cambiar la clave'),
                ft.Divider(height=20, color=ft.Colors.BLUE),
                ft.Row([btn_cancelar_usr, btn_grabar_usr])
            ], 
            scroll=ft.ScrollMode.AUTO
        )
        page.update()

    def nuevo_usuario(e):
        qid.value = 0
        qusername.value = ''
        qname.value = ''
        qemail.value = ''
        qrole.value = 1
        qpassword.value = ''
        qpassword_conf.value = ''
        contenido.content = ft.Column(        
            [
                ft.Text('Nuevo usuario', size=28, weight=ft.FontWeight.BOLD),
                qid, qusername, qname, qemail, qrole, 
                ft.Row([qpassword, qpassword_conf]), 
                ft.Row([btn_cancelar_usr, btn_grabar_nuevo_usr])
            ], 
            scroll=ft.ScrollMode.AUTO
        )
        page.update()


    # Zona Productos
    qbuscar = ft.TextField(label='Producto', width=300)
    qprod = ft.TextField(label='Item', width=300)
    qdescrp = ft.TextField(label='Descripcion', width=300)
    qqty = ft.TextField(label='Cantidad', width=200)
    qprice = ft.TextField(label='Precio', width=200)
    qprice_venta = ft.TextField(label='Precio de Venta', keyboard_type=ft.KeyboardType.NUMBER, width=200)
    qincdec = ft.TextField(label='Valor', keyboard_type=ft.KeyboardType.NUMBER, width=200)

    def mod_producto(e):
        qincdec.value = 1
        q1 = f'SELECT * FROM mstocks_items WHERE id = {e.control.cells[0].content.value}'
        cursor.execute(q1)
        prod = cursor.fetchone()
        q1 = f'SELECT * FROM mstocks_imagenes WHERE id_item = {e.control.cells[0].content.value}'
        cursor.execute(q1)
        img = cursor.fetchone()
        imagen = 'axm.png'
        if (img is not None):
            buffer = BytesIO(img[1])
            encoded_image = base64.b64encode(buffer.getvalue()).decode("utf-8") 
            imagen = f"data:image/png;base64,{encoded_image}"
        qid.value = prod[0]
        qprod.value = prod[1]
        qdescrp.value = prod[2]
        qqty.value = str(prod[4])
        qprice.value = str(prod[5])
        qprice_venta.value = str(prod[6])
        q1 = f'SELECT A.type, A.item, A.fromqty, A.toqty, A.fromprice, A.toprice, A.date_added, B.username FROM mstocks_logs A LEFT JOIN mstocks_users B on B.id = A.user WHERE A.item = {qid.value} ORDER BY A.date_added DESC, A.id DESC;'
        cursor.execute(q1)
        result = cursor.fetchall()
        logs = []
        for res in result:
            if (res[0] == 1):
                accion = 'Ingreso'
                desde = res[2]
                hasta = res[3]
            elif (res[0] == 2):
                accion = 'Egreso'
                desde = res[2]
                hasta = res[3]
            else:
                accion = 'Precio'
                desde = res[4]
                hasta = res[5]
            logs.append([accion, desde, hasta, res[7
            ], res[6]])

        contenido.content = ft.Column(        
            [
                # ft.Text('Modificacion de un Producto', size=28, weight=ft.FontWeight.BOLD), 
                ft.Divider(height=20, color=ft.Colors.BLUE),
                ft.Row([qincdec, btn_incrementar, btn_decrementar]),
                ft.Divider(height=20, color=ft.Colors.BLUE),
                ft.Row([
                    qprod, qdescrp, 
                ]),
                ft.Row([
                    qqty, qprice, qprice_venta,
                ]),
                ft.Row([btn_cancelar_prod, btn_grabar_prod]),
                ft.Divider(height=20, color=ft.Colors.BLUE),
                ft.Row([
                    ft.Image(src=imagen, width=100, height=100),
                    ft.Column([
                        btn_borrar_imagen, btn_file_picker
                    ])
                ]),
                ft.Divider(height=20, color=ft.Colors.BLUE),

                ft.DataTable(
                    columns=[
                        ft.DataColumn(label="Tipo"),
                        ft.DataColumn(label="Desde"),
                        ft.DataColumn(label="Hasta"),
                        ft.DataColumn(label="Usuario"),
                        ft.DataColumn(label="Fecha"),
                    ],
                    rows=[
                        ft.DataRow(
                            cells=[
                                ft.DataCell(ft.Text(log[0])),
                                ft.DataCell(ft.Text(str(log[1]))),
                                ft.DataCell(ft.Text(str(log[2]))),
                                ft.DataCell(ft.Text(log[3])),
                                ft.DataCell(ft.Text(str(log[4])[0:10])),
                            ]
                        ) for log in logs
                    ]
                ) 



            ], 
            scroll=ft.ScrollMode.AUTO
        )
        page.update()

    def fnc_nuevo_prod(e):
        qid.value = 0
        qprod.value = ''
        qdescrp.value = ''
        qqty.value = 0
        qprice.value = 0
        qprice_venta.value = 0
        contenido.content = ft.Column(        
            [
                ft.Text('Nuevo Producto', size=28, weight=ft.FontWeight.BOLD),
                qid, 
                ft.Row([qprod, qdescrp]),
                ft.Row([qqty, qprice, qprice_venta]),
                ft.Row([btn_cancelar_prod, btn_grabar_nuevo_prod])
            ], 
            scroll=ft.ScrollMode.AUTO
        )
        page.update()

    def mostrar_productos():
        prods = []
        if (len(qbuscar.value) > 0):
            q1 = f'SELECT id, CONCAT(A.name, " (", A.descrp, ")"), A.qty, A.price, A.price_venta, B.imagen FROM mstocks_items A LEFT JOIN mstocks_imagenes B ON B.id_item = A.id WHERE A.name like "%{qbuscar.value}%" ORDER BY A.name'
            cursor.execute(q1)
            items = cursor.fetchall()
            for item in items:
                imagen = 'axm.png'
                if (item[5] is not None):
                    buffer = BytesIO(item[5])
                    encoded_image = base64.b64encode(buffer.getvalue()).decode("utf-8") 
                    imagen = f"data:image/png;base64,{encoded_image}"
                prods.append([item[0], item[1], item[2], item[3], item[4], imagen])

        settings.contenido.content = ft.Column(        
            [
                ft.Row([
                    qbuscar, btn_buscar_prod, btn_nuevo_prod,
                ]),
                ft.Divider(),
                ft.Column(
                [
                    ft.DataTable(
                        columns=[
                            ft.DataColumn(label="ID", visible=False),
                            ft.DataColumn(label="Producto"),
                            ft.DataColumn(label="Stock"),
                            ft.DataColumn(label="Costo"),
                            ft.DataColumn(label="Venta"),
                            ft.DataColumn(label="Imagen"),
                        ],
                        rows=[
                            ft.DataRow(
                                on_select_change=lambda e: mod_producto(e),
                                cells=
                                [
                                    ft.DataCell(ft.Text(prod[0]), visible=False),
                                    ft.DataCell(ft.Text(prod[1])),
                                    ft.DataCell(ft.Text(str(prod[2]))),
                                    ft.DataCell(ft.Text(str(prod[3]))),
                                    ft.DataCell(ft.Text(str(prod[4]))),
                                    ft.DataCell(ft.Image(src=imagen, width=100, height=100), show_edit_icon=True),
                                ]
                            ) for prod in prods
                        ]
                    ) 
                ])
            ], scroll=ft.ScrollMode.AUTO
        )  if settings.log_usuario.value != '' else page.show_dialog(ft.SnackBar(ft.Text(f"Debe Ingresar primero")))
        page.update()


    btn_buscar_prod = ft.Button(content="Buscar", on_click=personas.mostrar_personas, bgcolor=ft.Colors.BLUE, width=140)
    btn_nuevo_prod = ft.Button(content="Nuevo", on_click=fnc_nuevo_prod, bgcolor=ft.Colors.BLUE, width=140)
    
    def fnc_cancelar_prod():
        mostrar_productos()

    def fnc_grabar_prod():
        if (len(qprod.value) > 0 and len(qdescrp.value) > 0 and len(qqty.value) > 0 and len(qprice.value) > 0 and len(qprice_venta.value) > 0):
            fecha = date.today()
            if (qid.value == 0):
                q1 = f'INSERT INTO mstocks_items (name, descrp, category, qty, price, price_venta, date_added) VALUES ("{qprod.value}", "{qdescrp.value}", 0, {qqty.value}, {qprice.value}, {qprice_venta.value}, "{fecha}")'
                cursor.execute(q1)
                q1 = f'SELECT LAST_INSERT_ID()'
                cursor.execute(q1)
                qid.value = cursor.fetchone()[0]
                old_qty = 0
                old_price_venta = 0

            else:
                q1 = f'UPDATE mstocks_items SET name = "{qprod.value}", descrp = "{qdescrp.value}", category = 0, qty = {qqty.value}, price = {qprice.value}, price_venta = {qprice_venta.value}, date_added = "{fecha}" WHERE id = {qid.value}' 
                cursor.execute(q1)

                q1 = f'SELECT * FROM mstocks_items WHERE id = {qid.value}'
                cursor.execute(q1)
                old = cursor.fetchone()
                old_qty = old[4]
                old_price_venta = old[6]
                fecha = date.today()

            if (old_qty != qqty.value):
                q1 = f'INSERT INTO mstocks_logs (id, type, item, fromqty, toqty, fromprice, toprice, date_added, user) VALUES (0, 1, {qid.value}, {old_qty}, {qqty.value}, 0, 0, "{fecha}", {id_usuario.value})'
                cursor.execute(q1)

            if (old_price_venta != qprice_venta.value):
                q1 = f'INSERT INTO mstocks_logs (id, type, item, fromqty, toqty, fromprice, toprice, date_added, user) VALUES (0, 3, {qid.value}, 0, 0, {old_price_venta}, {qprice_venta.value}, "{fecha}", {id_usuario.value})'
                cursor.execute(q1)

            mostrar_productos()
        else:
            page.show_dialog(ft.SnackBar(ft.Text(f"Todos los campos deben estar con datos")))

    def fnc_borrar_imagen():
        q1 = f'DELETE FROM mstocks_imagenes WHERE id_item = {qid.value}' 
        cursor.execute(q1)
        mostrar_productos()

    def fnc_incrementar():
        fnc_incdec('INC')

    def fnc_decrementar():
        fnc_incdec("DEC")

    def fnc_incdec(direccion):
        if (direccion == 'INC'):
            q1 = f'UPDATE mstocks_items SET qty = qty + {qincdec.value} WHERE id = {qid.value}'
            type = 1
            toqty = int(qqty.value) + int(qincdec.value)
        else:
            q1 = f'UPDATE mstocks_items SET qty = qty - {qincdec.value} WHERE id = {qid.value}'
            type = 2
            toqty = int(qqty.value) - int(qincdec.value)
        cursor.execute(q1)
        fecha = date.today()
        q1 = f'INSERT INTO mstocks_logs (id, type, item, fromqty, toqty, fromprice, toprice, date_added, user) VALUES (0, {type}, {qid.value}, {qqty.value}, {toqty}, 0.0, 0.0,  "{fecha}", {id_usuario.value})'
        cursor.execute(q1)
        mostrar_productos()


    btn_cancelar_prod = ft.Button(content="Cancelar", on_click=fnc_cancelar_prod, bgcolor=ft.Colors.BLUE, width=200)
    btn_grabar_prod = ft.Button(content="Grabar", on_click=fnc_grabar_prod, bgcolor=ft.Colors.BLUE, width=200)
    btn_borrar_imagen = ft.Button(content="Borrar imagen", on_click=fnc_borrar_imagen, bgcolor=ft.Colors.BLUE, width=200)
    btn_grabar_nuevo_prod = ft.Button(content="Grabar", on_click=fnc_grabar_prod, bgcolor=ft.Colors.BLUE, width=200)
    btn_file_picker = ft.Button(content="Seleccionar imagen", icon=ft.Icons.FOLDER_OPEN, action=ft.PickFiles(file_picker, allow_multiple=False), bgcolor=ft.Colors.BLUE, width=200)
    btn_incrementar = ft.Button(content="Incrementar", on_click=fnc_incrementar, bgcolor=ft.Colors.BLUE, width=200)
    btn_decrementar = ft.Button(content="Decrementar", on_click=fnc_decrementar, bgcolor=ft.Colors.BLUE, width=200)

    # Zona de Salir
    def mostrar_salir(e=None):
        settings.log_usuario.value = ''
        settings.log_password.value = ''
        login.mostrar_ingresar()

    # Menú lateral
    menu = ft.Container(
        width=180,
        padding=10,
        bgcolor=ft.Colors.WHITE, #BLUE_GREY_50,
        border_radius=10,
        content=ft.Column([
            ft.Image(src='bosquetaoista/hunglin.jpg', width=150, height=40),
            ft.Divider(),
            ft.Button("Ingresar", width=150, on_click=login.mostrar_ingresar), 
            ft.Button("Personas", width=150, on_click=personas.mostrar_personas),
            ft.Button("Agenda", width=150, on_click=mostrar_usuarios),
            ft.Button("Eventos", width=150, on_click=login.mostrar_ingresar), 
            ft.Button("Casas", width=150, on_click=mostrar_usuarios),
            ft.Button("Grados", width=150, on_click=grados.mostrar_grados),
            ft.Button("Tipo Eventos", width=150, on_click=tipoeventos.mostrar_tipoeventos), 
            ft.Button("Tipo Extras", width=150, on_click=tipoextras.mostrar_tipoextras),
            ft.Button("Libros", width=150, on_click=mostrar_usuarios),
            ft.Button("Actas Lista", width=150, on_click=mostrar_usuarios),
            ft.Button("Salir", width=150, on_click=mostrar_salir),
        ])
    )
    page.update()

    # Distribución principal
    page.add(
        ft.Column([
            ft.Row([
                menu,
                settings.contenido,
            ], expand=True, vertical_alignment=ft.CrossAxisAlignment.STRETCH),
        ], expand=True)
    )

    # Pantalla inicial
    login.mostrar_ingresar()
    page.update()


if __name__ == "__main__":
    ft.run(main)
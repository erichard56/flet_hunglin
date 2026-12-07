import flet as ft
import hashlib
import random

import settings
import hunglin

# Zona de Ingreso de usuario y clave
def mostrar_ingresar(e=None):
    settings.log_usuario.value = ''
    settings.log_password.value = ''
    settings.contenido.content = ft.Column(
        [
            ft.Column(
            [
                ft.Divider(),
                ft.Image(src='bosquetaoista/EscuelaTaoistaHungLin.jpg'),
                ft.Divider(),
                ft.Row([
                    settings.log_usuario, settings.log_password, btn_ingresar
                ])
            ]), 
        ]
    )

def fnc_ingresar(e: ft.ControlEvent) -> None:
    q1 = f'SELECT id, usuario, clave, privs FROM bosquetaoista_persona WHERE usuario = "{settings.log_usuario.value}"'
    settings.cursor.execute(q1)
    qpersona = settings.cursor.fetchone()
    if (qpersona is not None):
        clave2 = hashlib.md5(settings.log_password.value.encode()).hexdigest()
        if (qpersona[2] == clave2):
            settings.log_id.value = qpersona[0]
            settings.log_privs = qpersona[3]
            q1 = f'SELECT COUNT(*) FROM bosquetaoista_frase'
            settings.cursor.execute(q1)
            cant = settings.cursor.fetchone()
            nid = random.randint(1, int(cant[0]))
            q1 = f'SELECT frase, detalle FROM bosquetaoista_frase WHERE id = {nid}'
            settings.cursor.execute(q1)
            frase = settings.cursor.fetchone()
            settings.contenido.content = ft.Column([
                ft.Divider(),
                ft.Image(src='bosquetaoista/EscuelaTaoistaHungLin.jpg'),
                ft.Divider(),
                ft.Text(frase[0], size=20, text_align=ft.TextAlign.CENTER),
                ft.Text(frase[1], size=16, text_align=ft.TextAlign.CENTER),
                ft.Divider(),
            ])
        else:
            settings.state.pagina.show_dialog(ft.SnackBar(ft.Text("Usuario o Clave Invalido")))

    else:
        settings.state.pagina.show_dialog(ft.SnackBar(ft.Text("Usuario o Clave Invalido")))

btn_ingresar = ft.Button(content="Ingresar", on_click=fnc_ingresar, bgcolor=ft.Colors.BLUE, width=120)


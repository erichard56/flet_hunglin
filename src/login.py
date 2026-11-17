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
    q1 = f'SELECT id, usuario, clave, is_superuser, is_staff FROM bosquetaoista_persona WHERE usuario = "{settings.log_usuario.value}"'
    settings.cursor.execute(q1)
    qpersona = settings.cursor.fetchone()
    if (qpersona is not None):
        clave2 = hashlib.md5(settings.log_password.value.encode()).hexdigest()
        if (qpersona[2] == clave2):
            settings.log_id.value = qpersona[0]
            settings.log_is_superuser = qpersona[3]
            settings.log_is_staff = qpersona[4]
            nid = random.randint(1, 110)
            q1 = f'SELECT frase, detalle FROM bosquetaoista_frase WHERE id = {settings.log_id.value}'
            settings.cursor.execute(q1)
            frase = settings.cursor.fetchone()
            settings.contenido.content = ft.Column([
                ft.Divider(),
                ft.Image(src='bosquetaoista/EscuelaTaoistaHungLin.jpg'),
                ft.Divider(),
                ft.Text(frase[0], size=18, text_align=ft.TextAlign.CENTER),
                ft.Text(frase[1], size=14, text_align=ft.TextAlign.CENTER),
                ft.Divider(),
            ])
        else:
            settings.log_usuario.value = None
            settings.log_password.value = None
            settings.log_id.value = None
            settings.state.pagina.show_dialog(ft.SnackBar(ft.Text("Usuario o Clave Invalido")))

    else:
        settings.log_usuario.value = None
        settings.log_password.value = None
        settings.log_id.value = None
        settings.state.pagina.show_dialog(ft.SnackBar(ft.Text("Usuario o Clave Invalido")))

btn_ingresar = ft.Button(content="Ingresar", on_click=fnc_ingresar, bgcolor=ft.Colors.BLUE, width=120)


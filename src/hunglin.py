# • Configura tu bloque de servidor en NGINX (/etc/nginx/sites-available/flet):
# nginx
# -----
# server {
#     listen 80;
#     server_name tu_dominio_o_ip;

#     location / {
#         proxy_pass http://127.0.0.1:8500; # Cambia al puerto de tu app Flet
#         proxy_http_version 1.1;
#         proxy_set_header Upgrade $http_upgrade;
#         proxy_set_header Connection "upgrade";
#         proxy_set_header Host $host;
#         proxy_cache_bypass $http_upgrade;
#     }
# }
#
# Verificar la configuración y reiniciar NGINX:
# bash
# ----
# sudo nginx -t
# sudo systemctl restart nginx


import flet as ft
import flet_datatable2 as ftd

import ssl
import os

import settings
import login
import tipoextras
import tipoeventos
import grados
import casas
import personas
import eventos
import agendas
import libros
import actas

# Globally disable SSL certificate verification
ssl._create_default_https_context = ssl._create_unverified_context

# from io import BytesIO
# import base64
# from datetime import date
# import shutil


os.environ["FLET_SECRET_KEY"] = "tu_clave_secreta_segura"


def main(page: ft.page):
    settings.state.pagina = page
    page.title = "HUNGLIN"
    page.window.width = 1000
    page.window.height = 700
    page.padding = 20

    # Zona de Salir
    def mostrar_salir(e=None):
        settings.log_usuario.value = ''
        settings.log_password.value = ''
        settings.log_is_superuser = 0
        login.mostrar_ingresar()

    # Menú lateral
    menu = ft.Container(
        width=180,
        padding=10,
        bgcolor=ft.Colors.WHITE, #BLUE_GREY_50,
        border_radius=10,
        content=ft.Column([
            ft.Image(src='bosquetaoista/hunglin.ico', width=200),# height=40),
            ft.Divider(),
            ft.Button("Ingresar", width=150, on_click=login.mostrar_ingresar), 
            ft.Button("Personas", width=150, on_click=personas.mostrar_personas),
            ft.Button("Agendas", width=150, on_click=agendas.mostrar_agendas),
            ft.Button("Eventos", width=150, on_click=eventos.mostrar_eventos), 
            ft.Button("Casas", width=150, on_click=casas.mostrar_casas),
            ft.Button("Grados", width=150, on_click=grados.mostrar_grados),
            ft.Button("Tipo Eventos", width=150, on_click=tipoeventos.mostrar_tipoeventos), 
            ft.Button("Tipo Extras", width=150, on_click=tipoextras.mostrar_tipoextras),
            ft.Button("Libros", width=150, on_click=libros.mostrar_libros),
            ft.Button("Buscar Actas", width=150, on_click=actas.buscar_actas),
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
    ft.run(main, upload_dir="assets/Images")
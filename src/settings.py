import flet as ft
import mysql.connector


# database
mydb = mysql.connector.connect(
    host = '127.0.0.1',        #'45.227.160.222',
    user = 'root',      #'uv029301_mstocks',
    password = 'Mer2#lin', #'mstocksuv029301mstocks',
    database = 'hunglin'
)
cursor = mydb.cursor()


# login
log_usuario = ft.TextField(label="Usuario", width=200, autofocus=True)
log_password = ft.TextField(label="Clave", password=True, can_reveal_password=True, width=200)
log_id = ft.TextField(label="id_usuario")
log_is_superuser: int
log_is_staff: int

contenido = ft.Container(
    expand=True,
    padding=20,
    border=ft.Border.all(1, ft.Colors.GREY_400),
    border_radius=10,
)

ddsuper = ft.Dropdown(
    value=0,
    options=[
        ft.DropdownOption(key=1, text='Si'),
        ft.DropdownOption(key=0, text='No'),
    ]
)

ddstaff = ft.Dropdown(
    value=0,
    options=[
        ft.DropdownOption(key=1, text='Si'),
        ft.DropdownOption(key=0, text='No'),
    ]
)

import flet as ft

from dataclasses import dataclass, field
import datetime
import mysql.connector
import os

os.environ["FLET_SECRET_KEY"] = "flet-hunglin"

# database local
mydb = mysql.connector.connect(
    host = '127.0.0.1',        #'45.227.160.222',
    user = 'root',
    password = 'Mer2#lin',
    database = 'hunglin'
)
# database de produccion
# mydb = mysql.connector.connect(
#     host = '45.162.169.97',
#     user = 'hunglin',
#     password = 'Rafaela4840',\
#     database = 'hunglin'
# )
cursor = mydb.cursor(buffered=True)


@dataclass
class State:
    file_picker: ft.FilePicker | None = None
    picked_files: list[ft.FilePickerFile] = field(default_factory=list)
    pagina: ft.page = None

state = State()


def convert_fecha(fecha):
    if (fecha):
        if ('/' in fecha):
            f = fecha.split('/')
        elif ('.' in fecha):
            f = fecha.split('.')
        else:
            return (None)

        if (len(f) == 3):
            dia = int(f[0])
            mes = int(f[1])
            anio = int(f[2])
            if ((1 <= dia <= 31) and (1 <= mes <= 12) and (1900 < anio)):
                return(datetime.date(anio, mes, dia))
            else:
                return(None)
        else:
            return(None)
    else:
        return(None)


# login
log_usuario = ft.TextField(label="Usuario", width=200, autofocus=True)
log_password = ft.TextField(label="Clave", password=True, can_reveal_password=True, width=200)
log_id = ft.TextField(label="id_usuario")
log_is_superuser: int = 0
log_is_staff: int = 0

ruta = os.getcwd()
ruta = '/'.join([ruta[:ruta.find('.flet')], 'src/assets/Images/libros/'])

contenido = ft.Container(
    expand=True,
    padding=20,
    border=ft.Border.all(1, ft.Colors.GREY_400),
    border_radius=10,
)


# Definiciones de DropDown
ddSuper = ft.Dropdown(
    label='Superuser',
    value=0,
    options=[
        ft.DropdownOption(key=1, text='Si'),
        ft.DropdownOption(key=0, text='No'),
    ]
)

ddStaff = ft.Dropdown(
    label='Staff',
    value=0,
    options=[
        ft.DropdownOption(key=1, text='Si'),
        ft.DropdownOption(key=0, text='No'),
    ]
)

ddestado = ft.Dropdown(
    value=1,
    options=[],
)
ddestadoTodos = ft.Dropdown(
    label="Estados",
    value=1,
    options=[ft.DropdownOption(key=0, text='Todos')],
)
q1 = f'SELECT id, nombre FROM bosquetaoista_tipoestado ORDER BY nombre'
cursor.execute(q1)
estados = cursor.fetchall()
for estado in estados:
    ddestado.options.append(ft.DropdownOption(key=estado[0], text=estado[1]))
    ddestadoTodos.options.append(ft.DropdownOption(key=estado[0], text=estado[1]))

ddcasaestado = ft.Dropdown(
    value=1,
    options=[
        ft.DropdownOption(key=1, text='Activas'),
        ft.DropdownOption(key=0, text='No Activas'),
    ]
)
ddcasaestadoTodos = ft.Dropdown(
    label="Estados",
    value=1,
    options=[
        ft.DropdownOption(key=2, text='Todas'),
        ft.DropdownOption(key=1, text='Activas'),
        ft.DropdownOption(key=0, text='No Activas'),
    ],
)


ddgrado = ft.Dropdown(
    value=1,
    options=[],
)
ddgradoTodos = ft.Dropdown(
    label="Grados",
    value=0,
    options=[ft.DropdownOption(key=0, text='Todos')],
)
q1 = f'SELECT id, nombre FROM bosquetaoista_grado ORDER BY nombre'
cursor.execute(q1)
grados = cursor.fetchall()
for grado in grados:
    ddgrado.options.append(ft.DropdownOption(key=grado[0], text=grado[1]))
    ddgradoTodos.options.append(ft.DropdownOption(key=grado[0], text=grado[1]))

ddcasa = ft.Dropdown(
    value=1,
    options=[]
)
ddcasaTodos = ft.Dropdown(
    label="Casas",
    value=0,
    options=[ft.DropdownOption(key=0, text='Todas')]
)
ddcasapractica = ft.Dropdown(
    value=1,
    options=[]
)
ddcasapracticaTodos = ft.Dropdown(
    label="Casas",
    value=0,
    options=[ft.DropdownOption(key=0, text='Todas')]
)
ddresponsablecasa = ft.Dropdown(
    value=1,
    options=[ft.DropdownOption(key=0, text='---------')]
)
ddresponsablecasaTodos = ft.Dropdown(
    label="Casas",
    value=0,
    options=[ft.DropdownOption(key=0, text='Todas')]
)
q1 = f'SELECT id, nombre, activa FROM bosquetaoista_casa ORDER BY nombre'
cursor.execute(q1)
casas = cursor.fetchall()
for casa in casas:
    ddcasa.options.append(ft.DropdownOption(key=casa[0], text=casa[1]))
    ddcasaTodos.options.append(ft.DropdownOption(key=casa[0], text=casa[1]))
    if (int(casa[2]) == 1):
        ddcasapractica.options.append(ft.DropdownOption(key=casa[0], text=casa[1]))
        ddresponsablecasa.options.append(ft.DropdownOption(key=casa[0], text=casa[1]))
    ddcasapracticaTodos.options.append(ft.DropdownOption(key=casa[0], text=casa[1]))
    ddresponsablecasaTodos.options.append(ft.DropdownOption(key=casa[0], text=casa[1]))

ddtipodoc = ft.Dropdown(
    value=1,
    options=[],
)
q1 = f'SELECT id, nombre FROM bosquetaoista_tipodoc ORDER BY nombre'
cursor.execute(q1)
tipodocs = cursor.fetchall()
for tipodoc in tipodocs:
    ddtipodoc.options.append(ft.DropdownOption(key=tipodoc[0], text=tipodoc[1]))

ddtipocursante = ft.Dropdown(
    options=[],
)
q1 = f'SELECT id, nombre FROM bosquetaoista_tipocursante ORDER BY nombre'
cursor.execute(q1)
tipocursantes = cursor.fetchall()
for tipocursante in tipocursantes:
    ddtipocursante.options.append(ft.DropdownOption(key=tipocursante[0], text=tipocursante[1]))
ddtipocursante.value = ddtipocursante.options[0].key

ddtipoextra = ft.Dropdown(
    options=[],
)
q1 = f'SELECT id, nombre FROM bosquetaoista_tipoextra ORDER BY nombre'
cursor.execute(q1)
tipoextras = cursor.fetchall()
for tipoextra in tipoextras:
    ddtipoextra.options.append(ft.DropdownOption(key=tipoextra[0], text=tipoextra[1]))
ddtipoextra.value = ddtipoextra.options[0].key

ddtipoevento = ft.Dropdown(
    value=0,
    options=[]
)
q1 = f'SELECT id, nombre FROM bosquetaoista_tipoevento ORDER BY nombre'
cursor.execute(q1)
tipoeventos = cursor.fetchall()
for tipoevento in tipoeventos:
    ddtipoevento.options.append(ft.DropdownOption(key=tipoevento[0], text=tipoevento[1]))
ddtipoevento.value = ddtipoevento.options[0].key

ddevento = ft.Dropdown(
    value=0,
    options=[]
)
q1 = f'SELECT id, nombre FROM bosquetaoista_evento ORDER BY nombre'
cursor.execute(q1)
eventos = cursor.fetchall()
for evento in eventos:
    ddevento.options.append(ft.DropdownOption(key=evento[0], text=evento[1]))
ddevento.value = ddevento.options[0].key

ddpersona = ft.Dropdown(
    value=0,
    options=[]
)
q1 = f'SELECT id, CONCAT(apellido, ", ", nombre), estado_id FROM bosquetaoista_persona WHERE estado_id in (SELECT id from bosquetaoista_tipoestado WHERE nombre = "Activo") ORDER BY orden'
cursor.execute(q1)
personas = cursor.fetchall()
for persona in personas:
    ddpersona.options.append(ft.DropdownOption(key=persona[0], text=persona[1]))
ddpersona.value = ddpersona.options[0].key

ddcolores = ft.Dropdown(
    value = 0,
    options=[ft.DropdownOption(key=0, text='Todos')]
)
q1 = f'SELECT id, color FROM bosquetaoista_libro ORDER BY numero'
cursor.execute(q1)
colores = cursor.fetchall()
for color in colores:
    ddcolores.options.append(ft.DropdownOption(key=color[0], text=color[1]))
ddcolores.value = ddcolores.options[0].key

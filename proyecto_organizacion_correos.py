"""
Algoritmo “Organización y automatización de correos electrónicos”
Autor: Olivier Gaytán

Descripción: El programa lee la bandeja de entrada para poder buscar
palabras clave en correos, además de poder redactar y enviarlos periódicamente.
"""
import os
# la documentación de os se encuentra en:
# https://docs.python.org/3/library/os.html

import sys
# la documentación de sys se encuentra en:
# https://docs.python.org/3/library/sys.html#module-sys

import imaplib
# la documentación de imaplib se encuentra en:
# https://docs.python.org/3/library/imaplib.html#module-imaplib

import email
# la documentación de email se encuentra en:
# https://docs.python.org/3/library/email.html#module-email

import smtplib
# la documentación de smtplib se encuentra en:
# https://docs.python.org/3/library/smtplib.html#module-smtplib

from email.header import decode_header
# la documentación de email.header se encuentra en:
# https://docs.python.org/3/library/email.header.html#module-email.header

from email.message import EmailMessage
# la documentación de email.message se encuentra en:
# https://docs.python.org/3/library/email.message.html#module-email.message

from time import sleep
# la documentación de time.sleep se encuentra en:
# https://docs.python.org/3/library/time.html#time.sleep

import re
# la documentación de re se encuentra en:
# https://docs.python.org/3/library/re.html#module-re


# Evita que el programa se detenga al imprimir caracteres no soportados
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(errors="replace")

CARACTERES_PERMITIDOS = """
    abcdefghijklmnopqrstuvwxyz
    ABCDEFGHIJKLMNOPQRSTUVWXYZñÑáéíóú0123456789@./-_+
"""

TIPOS_ARCHIVO = [
    ["text", "plain", ".txt"],
    ["application", "pdf", ".pdf"],
    ["application",
     "vnd.openxmlformats-officedocument.spreadsheetml.sheet", ".xlsx"],
]


def validar_string(respuesta, caracteres_p):
    """Elimina cualquier caracter que no esté en 'CARACTERES_PERMITIDOS'"""

    texto = []
    for caracter in respuesta:
        if caracter in caracteres_p:
            texto.append(caracter)
    return ''.join(texto)


def pedir_entero_positivo(mensaje):
    """Pide un entero positivo hasta que este sea ingresado"""

    while True:
        try:
            valor = int(input(mensaje))
            if valor > 0:
                return valor
            print("Ingresa un número mayor que 0")
        except ValueError:
            print("Ingresa un número entero válido")


def pedir_si_no(mensaje):
    """Pide como respuesta 'si' o 'no', para evitar tener que escribir lo mismo
    cada vez que el programa pida un 'si' o un 'no',
    si la respuesta es diferente, se pregunta de nuevo
    hasta que sea correcta."""

    while True:
        respuesta = input(mensaje).strip().lower()
        respuesta = validar_string(respuesta, CARACTERES_PERMITIDOS)
        respuesta = respuesta.replace("í", "i")
        if respuesta in ("si", "no"):
            return respuesta
        print("Por favor escribe 'si' o 'no'")


def elegir_proveedor():
    """ Pide al usuario que escoja el proveedor (preferentemente gmail),
    y devuelve los servidores smtp, imap y el puerto adecuado"""

    print("1.Gmail \n2.Otro")
    while True:
        opcion = pedir_entero_positivo("Ingrese el número correspondiente: ")
        if opcion == 1:
            return "imap.gmail.com", "smtp.gmail.com", 465
        elif opcion == 2:
            print("\nEl programa funciona mejor con correos gmail, "
                  "puede haber errores al utilizar otro proveedor\n")
            servidor_imap = validar_string(
                input("Ingrese la dirección IMAP de su proveedor: "),
                CARACTERES_PERMITIDOS)
            servidor_smtp = validar_string(
                input("Ingrese la dirección SMTP de su proveedor: "),
                CARACTERES_PERMITIDOS)
            puerto = pedir_entero_positivo("Ingrese el puerto del proveedor: ")
            return servidor_imap, servidor_smtp, puerto
        print("Valor inválido")


def pedir_credenciales():
    """Pide el usuario y la clave de aplicación del correo
    electrónico y los valida con 'CARACTERES_PERMITIDOS'"""

    usuario = validar_string(input("\nUSUARIO: "), CARACTERES_PERMITIDOS)
    clave = validar_string(input("CLAVE DE APLICACIÓN: "),
                           CARACTERES_PERMITIDOS)
    return usuario, clave


def mostrar_menu():
    """Muestra el menú de opciones al usuario"""
    print("\n1. Buscar \n2. Escribir correo \n3. Salir\n")


def adjuntar_archivo(correo_escrito):
    """Adjunta un archivo al correo"""
    nombre = input("Escribe el nombre del archivo (sin extensión): ").strip()
    print("\nSelecciona el tipo de archivo:"
          "\n1. Archivo .txt \n2. Archivo PDF \n3. Archivo Excel")
    opcion = pedir_entero_positivo("Opción: ")
    if opcion > len(TIPOS_ARCHIVO):
        print("Opción inválida, el correo continuará sin archivo adjunto")
        return False

    tipo, subtipo, extension = TIPOS_ARCHIVO[opcion - 1]
    ruta = "./" + nombre + extension
    try:
        with open(ruta, "rb") as archivo:
            contenido = archivo.read()
    except OSError:
        print(f"No se pudo abrir '{ruta}', el correo continuará sin adjunto")
        return False

    correo_escrito.add_attachment(
        contenido,
        maintype=tipo,
        subtype=subtipo,
        filename=os.path.basename(ruta)
    )
    return True


def construir_correo(usuario):
    """Pide los datos del correo y devuelve el correo armado"""
    correo_escrito = EmailMessage()
    correo_escrito["From"] = usuario

    destinatario = input("\nDestinatario: ").strip()
    while "@" not in destinatario:
        destinatario = input("Escribe un correo válido: ").strip()
    correo_escrito["To"] = destinatario

    correo_escrito["Subject"] = input("Asunto: ")
    correo_escrito.set_content(input("Mensaje: "))

    if pedir_si_no("¿Deseas adjuntar un archivo?: ") == "si":
        adjuntar_archivo(correo_escrito)

    return correo_escrito


def enviar_correo(correo_escrito, servidor, puerto, usuario, clave):
    """Abre una conexión nueva en cada envío
    (el proveedor cierra la conexión después de cierto tiempo),
    devuelve True si se envió y False si hubo error"""

    try:
        if puerto == 465:
            conexion = smtplib.SMTP_SSL(servidor, puerto, local_hostname= 'localhost',timeout=30)
        else:
            conexion = smtplib.SMTP(servidor, puerto, local_hostname="localhost", timeout=30)
        with conexion as server:
            if puerto != 465:
                server.starttls()
            server.login(usuario, clave)
            server.send_message(correo_escrito)
        return True
    except smtplib.SMTPAuthenticationError:
        print("Usuario o clave de aplicación incorrectos")
    except smtplib.SMTPRecipientsRefused:
        print("El destinatario fue rechazado, "
              "intenta otra vez o revisa la dirección")
    except (smtplib.SMTPException, OSError) as e:
        print(f"No se pudo enviar el correo: {e}")
    return False


def envio_periodico(correo_escrito, servidor, puerto, usuario, clave):
    """Envía el correo de forma periódica,
    esperando determinados días entre cada envío"""

    frecuencia = pedir_entero_positivo("¿Cada cuántos días?: ")
    repetir = pedir_entero_positivo("¿Cuántas veces se enviará?: ")
    dias_hasta_ultimo = (repetir - 1) * frecuencia
    print(f"Se enviará cada {frecuencia} días, {repetir} veces "
          f"(el último envío será en {dias_hasta_ultimo} días). "
          "No cierres el programa.")

    for i in range(repetir):
        if enviar_correo(correo_escrito, servidor, puerto, usuario, clave):
            print(f"Correo {i + 1} de {repetir} enviado")
        else:
            print(f"Falló el envío {i + 1} de {repetir}")
        if i < repetir - 1:
            sleep(frecuencia * 86400)


def escribir_correo(servidor, puerto, usuario, clave):
    """Pregunta al usuario si quiere enviar el correo,
    y si requiere envío periódico"""

    correo_escrito = construir_correo(usuario)

    if pedir_si_no("¿Deseas enviarlo?: ") == "no":
        print("Envío cancelado")
        return

    if pedir_si_no("¿Deseas enviarlo periodicamente?: ") == "si":
        envio_periodico(correo_escrito, servidor, puerto, usuario, clave)
    elif enviar_correo(correo_escrito, servidor, puerto, usuario, clave):
        print("Correo enviado")


def decodificar_bytes(datos, codificacion):
    """Intenta con la codificación indicada; si falla, usa alternativas"""

    for cod in (codificacion, "utf-8", "latin-1"):
        if not cod:
            continue
        try:
            return datos.decode(cod)
        except (LookupError, UnicodeDecodeError):
            continue


def decodificar_texto(valor):
    """Decodifica los encabezados"""
    if valor is None:
        return ""
    partes = []
    for fragmento, codificacion in decode_header(str(valor)):
        if isinstance(fragmento, bytes):
            partes.append(decodificar_bytes(fragmento, codificacion))
        else:
            partes.append(fragmento)
    return "".join(partes)


def decodificar_payload(parte):
    """Decodifica el texto del correo"""

    payload = parte.get_payload(decode=True)
    if payload is None:
        return ""
    return decodificar_bytes(payload, parte.get_content_charset())


def obtener_cuerpo(msj):
    """Devuelve el texto del correo e ignora archivos adjuntos"""

    texto_plano = ""
    html = ""
    for parte in msj.walk():
        if parte.is_multipart():
            continue
        disposicion = str(parte.get("Content-Disposition", ""))
        if "attachment" in disposicion:
            continue
        tipo = parte.get_content_type()
        if tipo == "text/plain" and not texto_plano:
            texto_plano = decodificar_payload(parte)
        elif tipo == "text/html" and not html:
            html = decodificar_payload(parte)

    if texto_plano:
        return texto_plano
    sin_etiquetas = re.sub(r"<[^>]+>", " ", html)
    return re.sub(r"\s+", " ", sin_etiquetas).strip()


def conectar_imap(servidor, usuario, clave):
    """Devuelve la conexión IMAP con la bandeja abierta,
    o None si no es posible"""

    try:
        imap = imaplib.IMAP4_SSL(servidor)
        imap.login(usuario, clave)
    except (imaplib.IMAP4.error, OSError):
        print("No se pudo conectar o iniciar sesión, "
              "revisa tu conexión, usuario y clave de aplicación")
        return None

    estado, _ = imap.select("INBOX")
    if estado != "OK":
        print("No se pudo abrir la bandeja de entrada")
        imap.logout()
        return None
    return imap


def leer_correo(imap, id_msj):
    """Devuelve emisor, asunto y cuerpo o None si no es posible."""

    try:
        _, datos = imap.fetch(id_msj, "(BODY.PEEK[])")
        msj = email.message_from_bytes(datos[0][1])
        return [decodificar_texto(msj["From"]),
                decodificar_texto(msj["Subject"]),
                obtener_cuerpo(msj)]
    except Exception:
        return None


def contiene_palabras(texto, palabras_clave):
    """Regresa True si el texto contiene al menos una palabra clave"""

    texto = texto.lower()
    return any(palabra in texto for palabra in palabras_clave)


def guardar_resultados(resultados, ruta="resultados.txt"):
    """Guarda los correos encontrados en un archivo de texto"""

    try:
        with open(ruta, "w", encoding="utf-8") as archivo:
            for emisor, asunto, cuerpo in resultados:
                archivo.write(f"De: {emisor}\nAsunto: {asunto}\n\n")
                archivo.write(f"{cuerpo.strip()}\n")
                archivo.write("-" * 44 + "\n")
        print(f"Resultados guardados en {ruta}")
    except OSError:
        print("No se pudo guardar el archivo")


def buscar_correos(servidor_imap, usuario, clave):
    """Busca correos en la bandeja de entrada según palabras clave"""

    entrada = input("\nIngrese palabras clave separadas por comas: ")
    palabras_clave = [palabra.strip().lower()
                      for palabra in entrada.split(",")
                      if palabra.strip()]

    if not palabras_clave:
        print("No hay palabras clave para buscar")
        return []

    cantidad = pedir_entero_positivo("Revisar los últimos correos: ")

    imap = conectar_imap(servidor_imap, usuario, clave)
    if imap is None:
        return []

    _, msjs = imap.search(None, "ALL")
    todos_ids = msjs[0].split()

    if not todos_ids:
        print("La bandeja de entrada está vacía")
        imap.logout()
        return []

    if cantidad > len(todos_ids):
        print(f"Solo hay {len(todos_ids)} correos, revisando todos...")
        cantidad = len(todos_ids)

    ids = todos_ids[-cantidad:]

    resultados = []
    for id_msj in reversed(ids):
        fila = leer_correo(imap, id_msj)
        if fila is None:
            print(f"No se pudo leer el correo {id_msj.decode()}")
        elif contiene_palabras(" ".join(fila), palabras_clave):
            resultados.append(fila)

    imap.logout()

    for emisor, asunto, cuerpo in resultados:
        print("-" * 44)
        print(f"De: {emisor}")
        print(f"Asunto: {asunto}")
        print(f"\n{cuerpo.strip()}\n")
    print(f"\nCorreos con palabras clave encontrados: {len(resultados)}")

    if resultados and pedir_si_no(
            "¿Deseas guardar los resultados en un archivo?: ") == "si":
        guardar_resultados(resultados)

    return resultados


def main():
    """Funcion principal que decide qué hacer según la opción elegida"""

    servidor_imap, servidor_smtp, puerto = elegir_proveedor()
    usuario, clave = pedir_credenciales()

    while True:
        mostrar_menu()
        opcion = validar_string(input("Ingrese un número: "),
                                CARACTERES_PERMITIDOS)

        if opcion == "1":
            buscar_correos(servidor_imap, usuario, clave)
        elif opcion == "2":
            escribir_correo(servidor_smtp, puerto, usuario, clave)
        elif opcion == "3":
            print("Adios!")
            break
        else:
            print("Opción inválida")


main()

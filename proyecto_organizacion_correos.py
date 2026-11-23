
#Algoritmo “Organización y automatización de correos electrónicos”
#Autor: Olivier Gaytán
"""
Descripción: El programa lee la bandeja de entrada para poder buscar
palabras clave en correos, además de poder redactar y enviarlos periódicamente.
Para envio de correos: smtplib, EmailMessage
Para revisión de bandeja de entrada: imaplib, email
Para manejo de tiempo: time
Para salir del programa: sys
Para acceder a archivos : os





IMPORTANTE: Es necesario crear una contraseña de aplicación desde tu cuenta de google
Por ahora, el código funciona mejor con correos gmail

NOTA 1: si manda correo a una cuenta outlook, es posible que el mensaje tarde algunos días en llegar (cuarentena de correos microsoft)

NOTA 2: los archivos a adjuntar deben de estar en el mismo directorio que el programa principal

"""
import os
import sys
import imaplib
import email

#from email.mime.text import MIMEText
#from email.mime.multipart import MIMEMultipart
#from email.mime.base import MIMEBase
import smtplib
from email.header import decode_header
from email.message import EmailMessage
from time import sleep


caracteres_permitidos = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZñÑáéíóú0123456789@./-"

def validar_string(respuesta, caracteres_p):
    texto = []
    n = 0
    for _ in range(len(respuesta)):
        if respuesta[n] in caracteres_p:
            texto.append(respuesta[n])
            n += 1
        elif respuesta[n] not in caracteres_p:
            n+=1
    texto = ''.join(texto)
    return texto


def elegir_proveedor():
    #Da a elegir el proveedor de correo electrónico que utiliza el usuario

    proveedores = "1.Gmail \n2.Otro"
    print(proveedores)

elegir_proveedor()

try:
    proveedor_elegido = int(input("Ingrese el número correspondiente: "))
except ValueError:
    print("Valor inválido")       
    sys.exit(0)

if proveedor_elegido == 1:
    servidor_imap = "imap.gmail.com"
    servidor_smtp = "smtp.gmail.com"
    puerto = 465
elif proveedor_elegido == 2:
    print("\nEl programa funciona mejor con correos gmail, puede haber errores al utilizar otro proveedor\n")
    servidor_imap = validar_string(input("Ingrese la dirección IMAP de su proveedor: "), caracteres_permitidos)
    servidor_smtp = validar_string(input("Ingrese la dirección SMTP de su proveedor: "), caracteres_permitidos)
    puerto = int(input("Ingrese el puerto del proveedor: "))
else:
    print("Valor inválido")
    sys.exit(0)
 

usuario = validar_string(input("\nUSUARIO: "), caracteres_permitidos)
contraseña = validar_string(input("CLAVE DE APLICACIÓN: "), caracteres_permitidos)
#Pide el usuario y la contraseña del correo electrónico

def mostrar_menu():
    #muestra el menú de opciones al usuario
    opciones = "\n1. Buscar \n2. Escribir correo \n3. Salir\n"
    print(opciones)

def escribir_correo():
    correo_escrito = EmailMessage()
    correo = usuario
    clave = contraseña
    destinatario = input("\nDestinatario: ")
    correo_escrito["To"] = destinatario
    asunto = input("Asunto: ")
    correo_escrito["Subject"] = asunto
    mensaje = input("Mensaje: ")
    correo_escrito.set_content(mensaje)

    desea_adjuntar = validar_string(input("¿Deseas adjuntar un archivo?: ").lower().strip(),caracteres_permitidos)
    if desea_adjuntar == "si":
        nombre = input("Escribe el nombre del archivo: ")
        nombre_archivo = "./" + nombre

        print("\nSelecciona el tipo de archivo:\n1. Archivo .txt \n2. Archivo PDF \n3. Archivo Excel")
        archivo_elegido = int(input())

        if archivo_elegido == 1:
            tipo = "text"
            subtipo = "plain"
            nombre_archivo = nombre_archivo + ".txt"
        elif archivo_elegido == 2:
            tipo = "application"
            subtipo = "pdf"
            nombre_archivo = nombre_archivo + ".pdf"
        elif archivo_elegido == 3:
            tipo = "application"
            subtipo = "vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            nombre_archivo = nombre_archivo + ".xlsx"

    


        #adjunto de archivo
        ruta_archivo = nombre_archivo
        with open(ruta_archivo, "rb") as archivo:
            adjunto = archivo.read()

        correo_escrito.add_attachment(
            adjunto, 
            maintype=tipo, 
            subtype=subtipo, 
            filename=os.path.basename(ruta_archivo)
        )

    desea_enviar = validar_string(input("¿Deseas enviarlo?: ").lower().strip(),caracteres_permitidos)
    texto = f"subject: {asunto} \n\n {mensaje}"


    server = smtplib.SMTP_SSL(servidor_smtp, puerto, local_hostname="localhost")
    server.login(correo, clave)
    
    while desea_enviar != "si" and desea_enviar != "no":
        print("Por favor escribe 'si' o 'no'")
        desea_enviar = validar_string(input("¿Deseas enviarlo?: ").lower().strip(),caracteres_permitidos)

    if desea_enviar == "si":

        envio_periodico = validar_string(input("¿Deseas enviarlo periodicamente?: "), caracteres_permitidos)
        envio_periodico.strip().lower()
        while envio_periodico != "si" and envio_periodico != "no":
            print("Por favor escribe 'si' o 'no'")
            envio_periodico = validar_string(input("¿Deseas enviarlo periodicamente?: ").strip().lower(), caracteres_permitidos)

        if envio_periodico == "si":
            frecuencia = int(input("¿Cada cuántos días?: "))
            repetir = int(input("¿Durante cuántos días?: "))
            segundos = frecuencia*86400
            print(f"Correo enviado. se enviará cada {frecuencia} días por {repetir} días")
            for _ in range(repetir):
                server.sendmail(correo, destinatario, texto)
                sleep(segundos)
                
        elif envio_periodico == "no":
            server.send_message(correo_escrito)
            print("Correo enviado")
            
    elif desea_enviar == "no":
        print("Adios!")
        sys.exit(0)
        

mostrar_menu()

opcion_elegida = validar_string(input("Ingrese un número: "), caracteres_permitidos)

n=0

if opcion_elegida == "1":
    palabras_clave = list(input("\nIngrese palabras clave separadas por comas: ").split(","))
    total_palabras_clave = 0

    imap = imaplib.IMAP4_SSL(servidor_imap)
    imap.login(usuario, contraseña)

    imap.select("Inbox")

    _, msjs = imap.search(None, "ALL")

    nums_msjs = msjs[0].split()

    hasta = int(input("Revisar los últimos correos: "))
    hasta = hasta * -1

    ultimos_correos = nums_msjs[hasta:]
    todos = [[],[]]
    todos_asunto = todos[0]
    todos_emisor = todos[1]
    for nums_msjs in ultimos_correos:
        _, datos = imap.fetch(nums_msjs, '(RFC822)')

        for parte in datos:
            if isinstance(parte, tuple):
                msj = email.message_from_bytes(parte[1])
                asunto, encoding = decode_header(msj["Subject"])[0]

                if isinstance(asunto, bytes):
                    asunto = asunto.decode(encoding or "utf-8")

                asunto = msj.get('Subject')
                emisor = msj.get('From')
                todos_asunto.append(asunto)
                todos_emisor.append(emisor)

                print("-"*44)
                print(todos_asunto[n])
                print(todos_emisor[n])
                
                n+=1
                
    for palabras_clave in todos:
        total_palabras_clave += 1
    print(f"\nPalabras clave encontradas: {total_palabras_clave}")
elif opcion_elegida == "2":
    escribir_correo()
elif opcion_elegida == "3":
    print("Adios!")
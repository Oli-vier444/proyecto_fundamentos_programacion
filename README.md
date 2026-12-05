# proyecto_fundamentos_programacion
Repositorio para clase de fundamentos de programación semestre agosto-diciembre 2026

**Organización y automatización de correos electrónicos**

Olivier Sebastián Gaytán

A01716797

Hoy en día es indispensable tener un control sobre los correos electrónicos que se reciben, ya que por este medio de comunicación en ocasiones nos llegan noticias importantes, avisos u oportunidades, y otras veces recibimos mensajes sin importancia a los que es mejor ignorar. Por ello, he decidido hacer una herramienta que pueda ayudar a tener un mejor control sobre los correos, y poder filtrarlos mediante palabras clave, además, permitirá realizar el envío periódico de correos utilizando python, lo que será útil, por ejemplo, si se necesita mandar un reporte a cierta persona cada 30 días, cada semana, etc. La realización de este proyecto tendrá varios desafíos, los cuales tendré que resolver, será un reto implementar los conceptos que vemos en clase y utilizarlos para solucionar los problemas que surjan a lo largo del proceso.  

**Requisitos e instalación**

- Python 3 (de preferencia version 3.14 en adelante) (https://www.python.org/downloads/)
- No hay que instalar librerías externas: el programa solo usa módulos
  que ya vienen con Python.
- Una cuenta de correo con contraseña de aplicación (ver abajo).
- Conexión a internet.  

**¿Cómo ejecutar el proyecto?**  

Para ejecutar el programa correctamente es necesario crear una contraseña de aplicación desde tu cuenta de correo electrónico.  
Se proporcionó un correo de ejemplo y su clave de aplicación en la entrega del avance 8 (strings), así como en la entrega final.
No se puede agregar al repositorio por cuestiones de seguridad.  
El código funciona mejor con correos gmail.

Tutorial de cómo crear una contraseña de aplicación

gmail: https://www.youtube.com/watch?v=ckfyTVgF1T4  
outlook: https://www.youtube.com/watch?v=mrHFCc7apHg  
yahoo: https://www.youtube.com/watch?v=ZNsQQT9KoIU

NOTAS:

- El programa pide la clave de aplicación, no la contraseña normal.
  
- Se recomienda utilizar el correo de ejemplo y clave de aplicación proporcionados.

- Si manda correo a una cuenta outlook, es posible que el mensaje tarde algunos días en llegar (cuarentena de correos Microsoft).

- Los archivos a adjuntar deben estar en el mismo directorio desde el que se ejecuta el programa (se proporcionan archivos de ejemplo en el repositorio).

- Si el usuario decide hacerlo, el programa genera el archivo 'resultados.txt'.
- Es posible que no funcione correctamente en ciertas redes, para solucionar esto, utiliza datos móviles.

para ejecutar el programa, descárgalo y los archivos de ejemplo (opcional), ábrelo en un editor con python y corre  
~~~
python proyecto_organizacion_correos.py
~~~
en la terminal. También es posible darle a la flecha de ejecutar (VS code).    

    
Algoritmo en pseudocódigo:
~~~
Algoritmo “Organización y automatización de correos electrónicos”

"""
Algoritmo “Organización y automatización de correos electrónicos”
Entradas
- correo electrónico (string)
- contraseña (string)


1.INICIO
2.INGRESAR a correo electrónico del usuario
3.DEFINIR opciones = “ 1. Buscar
		                 2. Escribir correo
		                 3. Salir “
4.IMRPIMIR opciones
5.PEDIR al usuario que ingrese un número
6.GUARDAR en opcion_elegida
7.LEER bandeja de entrada
8.SI opcion_elegida == '1'
    8.1.PEDIR al usuario palabras clave 
    8.2.GUARDAR en palabras_clave
    8.3.DEFINIR total_palabras_clave = 0
    8.4.SI correo electrónico contiene cualquier palabra de palabras_clave
        8.5.1	SUMAR total_palabras_clave += 1
        8.5.2	IMPRIMIR correo electrónico
    8.5.SINO
        8.5.1	IMPRIMIR “No se encontraron las palabras ingresadas”
    8.6. IMPRIMIR total_palabras_clave
9.SI opción elegida == '2'
    9.1.PEDIR el destinatario
    9.2.PEDIR el asunto
    9.3.PEDIR el mensaje
    9.4.PREGUNTAR si el usuario lo desea enviar
    9.5.GUARDAR en desea_enviar
    9.6.SI desea enviar == 'si'
        9.6.1.	ENVIAR correo
		9.6.2.	PREGUNTAR si desea enviarlo periódicamente
		9.6.3.	GUARDAR en envio_periodico
		9.6.4.	SI envio_periodico == ´si´
			9.6.4.1. PREGUNTAR frecuencia en días
			9.6.4.2. GUARDAR en frecuencia
			9.6.4.2. ENVIAR correo cada frecuencia días
    9.7.SINO
        9.7.1.	GUARDAR correo
10.SINO
    10.1.PREGUNTAR si desea salir
    10.2.GUARDAR en desea_salir
    10.3.SI desea_salir == 'si'
    	10.3.1	FINSI
    10.4.	SINO
    	10.4.1REGRESAR a paso 4
11.FIN

Salidas
-total_palabras_clave (entero)
-
"""

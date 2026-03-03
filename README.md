# Proyecto yt-dlp
Este proyecto incorpora yt-dlp y FFmpeg y les añade una GUI para facilitar
la descarga de elementos ya sea audio o video.

Agradecimientos a mr.iosobbx por ayudarme a testear esta herramienta. 

--- 

## Requisitos
* Windows 10 o superior
* Conexión a internet
* CMD (Símbolo del sistema)
* Python instalado 

---
💡 NOTAS Importantes: 
* Todos los comandos tienen que ser en el CMD con permiso de administrador 
* Si ya tienes una versión de Python en especial de la Microsoft store o alguna otra  
  desactualizada lo mejor es borrarla y empezar de 0, Con el siguiente comando puedes borrar python 

```cmd
py uninstall --purge
```
---

## 1️⃣ Instalar Python en caso de no tenerlo 

1. Abre CMD como Administrador.
2. Ejecuta:

```cmd
winget install Python.Python.3.13.7 --source winget
```
3. Si durante la instalación aparece la opción “Add Python to PATH” márcala.
4. verifica la instalación:

```cmd
python --version
```

Debe mostrar algo como Python 3.13.x.

---

## 2️⃣ Instalar pip

Python ya trae pip, pero por si acaso:
```cmd
python -m ensurepip --upgrade
python -m pip install --upgrade pip
```

Verifica la instalación:
```cmd
pip --version
```
--- 
## 3️⃣ Instalar yt-dlp

Ahora instalamos yt-dlp 
```cmd
pip install -U yt-dlp
```
Verifica instalación:
```cmd
yt-dlp --version
```
--- 
## 4️⃣ Instalar CustomTkinter y dependencias adicionales
Estas dependencias son necesarias para que funcione la parte Grafica 
```cmd
pip install customtkinter
pip install pillow
```
--- 
## 5️⃣ Instalar FFmpeg

Sigue este video para instalar FFmpeg en Windows:
```
https://youtu.be/u9CWviZVWy8?si=s4Nt5hBamH5Xf9pH
```
A continuación el link de la pagina oficial.
```
https://www.ffmpeg.org/download.html
```

Solo necesitas hacer los pasos hasta el minuto 2:30 del video, la instalación  de yt-dlp que aparece omítela.

💡 Nota: FFmpeg debe estar agregado al PATH para que yt-dlp funcione correctamente con procesamiento de video, por eso es importante seguir los paso del video.

--- 

##  Como Usar La Herramienta

En la raiz del proyecto abre un CMD no importa si no tiene permisos de administrador y usa el siguiente comando: 
```cmd
python main.py
```
Al usar el comando se abrirá la aplicación y ya se podrá usar 

--- 
listo con eso ya puedes usar el proyecto el cual permite:
1. Descargar audio de casi cualquier sitio
2. Descargar videos de casi cualquier sitio 
3. Descargar Playlist ya sea en audio o en video (Solo YouTube)

--- 


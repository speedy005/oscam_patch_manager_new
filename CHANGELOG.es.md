# OSCam Patch-Manager 3.3.5

- Ventanas de actualización con versiones, progreso y registro de instalación más claros.
- Centro del sistema y Centro del receptor con nuevos iconos, diálogos adaptables y nombres en ocho idiomas.
- Las columnas del compilador se adaptan a la ventana. Abre la guía con el botón de ayuda o F1.
- Los clics y otros efectos vuelven a comprobar la salida de audio al iniciar y cambiar de dispositivo para gestionar breves retrasos tras la actualización.
- La pantalla de inicio usa chord.wav como alternativa en la selección automática de Impact.

---

# OSCam Patch-Manager 3.3.4

- Gracias a Kurtaran por señalar los problemas con el tamaño de las ventanas. La confirmación de actualización y el registro de instalación se adaptan al abrirse y al cambiar de monitor. Se pueden redimensionar manualmente.
- En Herramientas del sistema → Custom Build Tools se encuentra el nuevo compilador multiarquitectura de desarrollo propio. Gracias a Delpiero por la inspiración, reconocida también en los créditos.
- El compilador recuerda las carpetas de trabajo, fuentes y herramientas, comprueba los compiladores y detecta las versiones de OSCam y EMU en las fuentes seleccionadas. Se conserva el acceso directo al repositorio EMU. Los parches no se aplican automáticamente.
- Compilación estática y dinámica para ARM, Mipsel y SH4, por separado o en un lote de seis variantes. GigaBlue cuenta con un perfil dinámico independiente. Linux y Windows con WSL permiten ver el registro y el progreso en directo, cancelar, verificar binarios y exportar a ZIP.
- Los SDK se descargan por separado tras la confirmación y se verifican con SHA-256. Se avisa de las versiones obsoletas de OpenSSL. Usa solo fuentes y herramientas de confianza.
- La interfaz admite ocho idiomas y 85 temas. Se han traducido los botones, las ayudas emergentes y los mensajes del compilador. Las herramientas externas mantienen su salida original.
- SSH y SFTP se detienen antes del inicio de sesión si la clave del servidor confirmada para la sesión difiere de la guardada.

---

# OSCam Patch-Manager 3.3.3

Herramientas de compilación con carpeta de trabajo, copia y ejecución confirmada de scripts con registro en directo. Tres pestañas CAM, editor ampliado y diagnóstico. Comprueba la huella SSH antes de aceptarla para la sesión. Mensajes de instalación en la ventana de actualización. Se corrigió la superposición de botones de parches al cambiar el tema o el idioma.

---

# OSCam Patch-Manager 3.3.2

Herramientas de sistema redimensionables y editor más grande. Tema activo para CAM y pruebas de acceso FTP, FTPS, SFTP y SSH. Copias sin subcarpetas con fecha y hora en Auto-Backup dentro del programa y acceso directo a la carpeta. Corregida la visualización HTML en la consola. Prueba SSH con verificación de la clave del servidor. Detección de servicios systemd y scripts init.d, selección o ruta personalizada en el perfil y comprobación del proceso. Selección de archivos existentes. Al cerrar se puede guardar, descartar o cancelar. Copia automática y verificación sin reiniciar la CAM. Herramientas del sistema → Abrir carpeta de parches Emu (portable/output/). Se actualizaron los avisos sobre permisos para integrar complementos y subir carpetas.

---

# OSCam Patch-Manager 3.3.1

Perfiles de receptor, editor FTP/FTPS/SFTP con copia cifrada y restauración. Control SSH de una CAM mediante systemd o init.d. Herramientas de sistema con Style Mix, Auto Backup y System Cleaner con cuarentena.

---

# OSCam Patch-Manager 3.3.0

Archivos EMU separados, comprobación del destino y copia de seguridad antes de reemplazar. oscam-emu-802.patch / oscam-emu-803.patch

EMU 803 · https://github.com/speedy005/oscam-emu-803.git

La versión 3.3.0 incorpora las funciones de la versión de desarrollo 3.2.10. Se corrigieron los textos en turco del botón de actualización y de la escala de la interfaz. La actualización se aplica a 3.2.9.

---

# OSCam Patch-Manager 3.2.10

Renovar parche ofrece los cuatro métodos locales para EMU 802 y 803. La opción clásica 803 selecciona el repositorio correcto aunque esté preseleccionado el de 802. No se transfieren revisiones fijadas ni ramas personalizadas. Se conserva la verificación de versión.

---

# OSCam Patch-Manager 3.2.9

Creación clásica y comparación de GitHub para EMU 802 y 803 con verificación de versión. Ventana ampliada con barra, porcentaje y registro en directo. Reinicio opcional tras la instalación correcta.

Los nuevos controles, mensajes de progreso, errores de versión y el registro de instalación están disponibles en los ocho idiomas.

La barra de actualización usa un color de contraste del tema. Los errores al buscar actualizaciones al inicio muestran la causa una sola vez.

---

# OSCam Patch-Manager 3.2.8

La copia del registro y la del estado en directo son independientes. Los contadores se conservan al consultar el estado o cambiar de pestaña. No se puede copiar ni cortar el texto original. La ventana recuerda su tamaño y posición. En Windows, las copias de los perfiles se guardan en Receiver-Sicherungen en D:.

---

# OSCam Patch-Manager 3.2.7

Herramientas del receptor aparece antes de Elegir parche. Puedes obtener y copiar contadores de OSCam sin nombres, direcciones ni canales. HTTPS admite Digest y Basic a petición del servidor. Se distinguen los errores TLS, HTTP 401 y HTTP 403. Al guardar el perfil se mantienen las credenciales en memoria. El acceso HTTP local y la consulta cada 30 segundos requieren confirmación explícita para el receptor elegido. Se recomienda HTTPS.

La comprobación en directo procesa el XML de estado de OSCam y descarta el registro CDATA final. El diagnóstico muestra la ruta de la API, el código HTTP, el tipo de contenido y la fase de análisis. XML-OK confirma la lectura del estado. Solo se copian recuentos anónimos. HTTP no cifra los datos ni siquiera con Digest. Úsalo solo en una red local de confianza.

# OSCam Patch-Manager 3.2.6

¡Muchas gracias a Delpiero por sus ideas y las nuevas funciones que aportó con su versión modificada!

- Gestiona perfiles de receptores, abre WebIf en el navegador y consulta en directo el número de clientes y lectores. Puedes guardar las credenciales en el almacén seguro del sistema.
- La vista previa del registro solo muestra los tipos de eventos y su frecuencia. Se crea una copia de los perfiles antes de modificarlos. La herramienta de limpieza pone en cuarentena los archivos temporales antiguos.
- Genera un archivo oscam.conf local y abre directamente la carpeta de compilación.
- Consulta el día de la semana y prueba Style Mix, los cuatro temas de Delpiero y Speedy005 Neon Green. Puedes previsualizar y guardar un banner personalizado o restaurar el original.

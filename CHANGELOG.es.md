# OSCam Patch-Manager 3.4.5

- Los botones del menú principal muestran una sola línea y mantienen la misma altura y tamaño de letra en cada escala. La música solo se inicia automáticamente si se ha activado. Las sesiones anteriores ya no sobrescriben la opción al salir. Gracias a Kurtaran por el aviso.
- El modo público de GitHub muestra por separado la revisión de OSCam y los parches publicados para EMU 802 y 803. Distingue los flujos fallidos de las aprobaciones de seguridad pendientes.
- Por sugerencia de Kurtaran, el reproductor guarda la pista, posición, volumen y estado. Si estaba activo, continúa desde la posición guardada tras reiniciar o actualizar. Los efectos de sonido se pueden silenciar sin interrumpir la música.
- La descarga de parches incluye la fuente externa MOHAMED19OS/oscam-emu-patch con origen, revisión, EMU y SHA-256. Solo se guarda manualmente, sin aplicación automática ni aprobación de speedy005.

---

# OSCam Patch-Manager 3.4.4

- Elige cada cadena de herramientas y reutiliza las descargas verificadas. El color de la acción conserva la altura de los botones. Si speedy OSCam Git se queda atrás, el estado parpadea en naranja y muestra ambas revisiones. Al sincronizarse, parpadea en verde junto con la pregunta. Streamboard y GitHub aparecen por separado. Gracias a Kurtaran por la sugerencia.
- GitHub Control Center reúne la comprobación privada de revisiones y los flujos confirmados. La consola muestra pasos, enlaces y registros disponibles. Se elimina el botón de automatización de parches.

---

# OSCam Patch-Manager 3.4.3

- Revise la configuración y los lectores de OSCam por línea. El diagnóstico CAM es de solo lectura. Multi-Box Sync pide confirmación para cada receptor y ranura activa. Auto-Diff muestra los cambios de Git antes de guardar un parche nuevo. Gracias a Del Piero por las ideas de la versión 1.8.

---

# OSCam Patch-Manager 3.4.2

- Los botones del menú principal tienen la misma altura que «Crear parche». El texto, los iconos y los espacios se ajustan del 50 % al 200 %. El título de la consola se ha desplazado ligeramente hacia arriba.

---

# OSCam Patch-Manager 3.4.1

- Cancelar cierra la pantalla de inicio, detiene el sonido de inmediato y abre la ventana principal una sola vez, incluso después de una actualización.
- Los botones de parches y herramientas ocupan toda la fila. El espaciado y la altura se adaptan a la escala, los iconos y las etiquetas traducidas.

---

# OSCam Patch-Manager 3.4.0

- La carpeta del programa guarda la CAM, el script de inicio y la configuración cifrada por receptor y ranura verificada. Tras el cambio se recupera el estado previo del servicio. Si la recuperación es incierta, se conserva el registro.
- S3, S4 y NCam usan oscam-emu.patch para EMU 802 y 803. El parche anterior se conserva en un archivo .bak con fecha.
- El sonido de inicio se detiene al cancelar y al finalizar normalmente.

---

# OSCam Patch-Manager 3.3.9

- Para actualizar desde 3.3.8, ejecuta por separado el actualizador verificado de 3.3.9. El botón anterior puede fallar al leer las copias del instalador y sobrescribir backup.zip.
- Con Delpiero: resumen de receptores, multiboot y CAM, diagnóstico anónimo, historial de copias, espacio y diseñador CSS WebIF local.
- Al desactivar la música, la reproducción se detiene inmediatamente. El reproductor y la ventana principal muestran la misma selección.
- La actualización respeta las copias del instalador y conserva el archivo ZIP de respaldo anterior.

---

# OSCam Patch-Manager 3.3.8

- El reinicio conserva los argumentos de inicio. Al cambiar de perfil se restauran la pestaña y el puerto. Si el llavero está bloqueado, no se buscan credenciales antiguas. La restauración de CAM comprueba el estado del servicio antes y después de la copia de seguridad.
- La posición de la ventana se adapta a los cambios de DPI. La comparación CFG reconoce cabeceras de archivos adicionales. La confirmación de la subida comprueba el destino y el commit.
- Las revisiones de OSCam y del parche se muestran por separado para EMU 802 y 803. Si difieren, se puede confirmar la base verificada del parche publicado.

---

# OSCam Patch-Manager 3.3.7

- Cancelar en la pantalla de inicio detiene el arranque sin abrir la ventana principal.
- El despliegue de CAM incluye comparación de archivos, copias de seguridad y restauración. Git Sync muestra la revisión verificada del espejo y el estado de los flujos de EMU. Se ha revisado la reproducción de audio y las ventanas de actualización.
- Gracias a Delpiero por el prototipo de despliegue de CAM y las ideas para los pasos numerados, el espacio de trabajo local y el editor integrado de scripts de inicio.

# OSCam Patch-Manager 3.3.6

- Ventanas de actualización más compactas con tamaño inicial limitado y título destacado.
- El compilador recuerda el tamaño de la ventana. Antes de instalar o compilar puede crear la carpeta de trabajo tras confirmación. Si el campo está vacío propone OSCam-Builder en la carpeta personal.
- La ventana CAM muestra las huellas SSH esperada y recibida en un área desplazable. La discrepancia bloquea la conexión.
- Se comprueba de nuevo la salida de audio al iniciar. Al cerrar la ventana y reiniciar tras actualizar se deja tiempo para el sonido de salida.
- Gracias a la sugerencia de Kurtaran, el compilador multiarquitectura aparece ahora en primer lugar en las herramientas de compilación personalizadas.
- El centro del receptor admite perfiles multiboot independientes con ajustes WebIf y CAM, puertos, servicios y rutas por imagen. SSH y SFTP requieren verificar la huella SHA256 en el receptor para cada imagen y puerto. Guarda, carga o elimina los accesos en el llavero del sistema. FTP no cifra los datos.
- Selecciona manualmente la imagen activa. Las claves del servidor y los accesos guardados requieren el llavero del sistema desbloqueado. Linux admite Secret Service. Al cambiar de conexión se vacían los campos de contraseña.
- El perfil base permite comparar huellas SSH y SFTP modificadas en un diálogo sin aceptación automática.
- Se ha ocultado el botón de subida de EMU 802/803. Las funciones internas y las interfaces siguen disponibles.
- La búsqueda CAM detecta systemd, init.d y procesos OSCam y NCam con rutas dinámicas. Se mantienen las carpetas personalizadas y la selección manual. La búsqueda SFTP gestiona los tiempos de espera. El estado usa la ruta real del programa.
- La ventana CAM es más compacta. La prueba de audio en Windows de 3.3.5 a 3.3.6 confirmó los clics y efectos tras el reinicio automático y el sonido de cierre al salir.
- Para servicios nativos reconocidos se comprueban procesos y archivos PID, se avisa sobre killall y se verifica el reinicio. Otros procesos con el mismo nombre pueden verse afectados. Si cambia el propietario del directorio, se puede autorizar una vez o por perfil y servicio con opción de revocar. El propietario podría sustituir el programa tras la verificación.
- La gestión de CAM muestra los programas detectados y su estado. Las rutas de scripts, ejecutables y configuración se eligen por SFTP y se guardan por imagen. Si hay varias configuraciones, se debe elegir una. No se ejecutan scripts inseguros.
- Al salir y al reiniciar tras una actualización, el reproductor guarda la posición y libera el archivo musical y la salida de audio. Se conserva el volumen.
- Gracias a los comentarios de Kurtaran, el compilador multiarquitectura avisa de parches CFG/EMU duplicados y opciones incompatibles de bibliotecas estáticas. No aplica cambios automáticos. En Windows, un cambio solo en la hora de acceso ya no impide limpiar copias antiguas de los parches.

---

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

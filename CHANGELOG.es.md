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

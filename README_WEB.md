# Sistema de Gestión de Indexación - Versión Web

**Interfaz web moderna para gestionar la indexación masiva de URLs en Google Search Console**

---

## Características

**Interfaz web intuitiva** - No requiere conocimientos de programación
**Procesamiento en tiempo real** - Ve el progreso mientras se ejecuta
**Múltiples dominios** - Organiza URLs por pestañas de Excel (una pestaña = un dominio)
**Estadísticas en vivo** - Total, exitosas, fallidas, pendientes
**Reportes descargables** - Excel con resultados detallados
**Tres modos de operación** - Indexar, Eliminar o Revisar URLs
**Diseño personalizado** - Colores rosa pastel (#FA96AA) y azul oscuro (#3c5c7D)

---

## Inicio Rápido (3 Pasos)

### Iniciar la Aplicación

**Windows:**
```bash
# Doble clic en:
iniciar_aplicacion.bat
```

**Linux/Mac:**
```bash
./iniciar_aplicacion.sh
```

### Abrir en el Navegador

La aplicación se abrirá automáticamente en:
```
http://localhost:5000
```

### Subir Archivos y Procesar

1. Sube tu archivo JSON de credenciales de Google
2. Sube tu archivo Excel con las URLs
3. Selecciona la acción (Indexar/Eliminar/Revisar)
4. Clic en "Iniciar Procesamiento"

---

## Estructura del Proyecto

```
sistema-indexacion-web/
│
├── app.py                          # Aplicación Flask principal
├── iniciar_aplicacion.bat          # Ejecutor Windows
├── iniciar_aplicacion.sh           # Ejecutor Linux/Mac
├── requirements_web.txt            # Dependencias Python
├── MANUAL_USUARIO_WEB.txt          # Manual completo
│
├── templates/
│   └── index.html                  # Interfaz de usuario
│
├── static/
│   ├── css/
│   │   └── styles.css              # Estilos personalizados
│   └── js/
│       └── main.js                 # Lógica del frontend
│
├── uploads/                        # Archivos temporales (auto)
├── resultados_web/                 # Reportes generados (auto)
└── venv/                           # Entorno virtual (auto)
```

---

## Formato del Excel

### Estructura Obligatoria

Cada pestaña del Excel representa **un dominio**:

```
📄 PESTAÑA 1: ejemplo.com
┌──────────────────────────────┬────────────────────────────┐
│  Columna A                   │  Columna B                 │
│  (URLs a procesar)           │  (URLs no válidas)         │
├──────────────────────────────┼────────────────────────────┤
│ https://ejemplo.com/pagina-1 │ https://ejemplo.com/404    │
│ https://ejemplo.com/pagina-2 │ https://ejemplo.com/error  │
│ https://ejemplo.com/articulo │ https://ejemplo.com/old    │
└──────────────────────────────┴────────────────────────────┘

📄 PESTAÑA 2: mitienda.com
┌──────────────────────────────┬────────────────────────────┐
│  Columna A                   │  Columna B                 │
├──────────────────────────────┼────────────────────────────┤
│ https://mitienda.com/prod-1  │ https://mitienda.com/ago   │
│ https://mitienda.com/prod-2  │                            │
└──────────────────────────────┴────────────────────────────┘
```

### Reglas Importantes

✅ **SÍ hacer:**
- Una pestaña por dominio
- URLs completas (con https://)
- Columna A para URLs a procesar
- Columna B para URLs de referencia (opcional)

❌ **NO hacer:**
- Poner encabezados en la fila 1
- Mezclar dominios en la misma pestaña
- Usar URLs sin protocolo (sin https://)

 **Tip:** Descarga la plantilla de ejemplo desde la aplicación

---

## 🎯 Modos de Operación

### Indexar URLs
- **Qué hace:** Solicita a Google indexar las URLs
- **Columna usada:** Columna A
- **Cuándo usar:** Contenido nuevo o actualizado

### Eliminar URLs
- **Qué hace:** Solicita a Google retirar las URLs del índice
- **Columna usada:** Columna A
- **Cuándo usar:** Páginas obsoletas o eliminadas

### Revisar URLs
- **Qué hace:** Solo valida el formato de las URLs
- **Columna usada:** Ambas columnas
- **Cuándo usar:** Verificar antes de procesar

---

## Configuración de Google Cloud

### Paso 1: Crear Proyecto
1. Ve a [Google Cloud Console](https://console.cloud.google.com/)
2. Crear nuevo proyecto
3. Habilitar "Indexing API"

### Paso 2: Cuenta de Servicio
1. Crear cuenta de servicio
2. Rol: "Propietario"
3. Descargar credenciales JSON

### Paso 3: Search Console
1. Copiar el `client_email` del JSON
2. Agregarlo como Propietario en [Search Console](https://search.google.com/search-console)

📚 **Guía detallada:** Ver `MANUAL_USUARIO_WEB.txt`

---

## 📈Pantalla Durante el Procesamiento

```
┌─────────────────────────────────────────────────────┐
│  📊 Estado del Procesamiento                        │
├─────────────────────────────────────────────────────┤
│                                                     │
│  Procesando... ████████████████░░░░░░░ 75%          │
│                                                     │
│  URL Actual: https://ejemplo.com/pagina-123         │
│                                                     │
│  ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐    │
│  │  150    │ │   112   │ │    8    │ │   30    │    │
│  │  Total  │ │ Exitosas│ │ Fallidas│ │Pendientes│   │
│  └─────────┘ └─────────┘ └─────────┘ └─────────┘    │
│                                                     │
│  📝 Registro de Actividad:                          │
│  ✅ Autenticación exitosa                           │
│  📂 Procesando dominio: ejemplo.com                 │
│  ✅ Indexación solicitada: https://...              │
│  ...                                                │
│                                                     │
│         📥 [Descargar Reporte Excel]                │
└─────────────────────────────────────────────────────┘
```

---

## 🔧 Solución de Problemas

### Error: "403 Forbidden"
**Causa:** La cuenta de servicio no tiene permisos  
**Solución:** Agregar el email en Search Console como Propietario

### Error: "429 Too Many Requests"
**Causa:** Excediste la cuota diaria (200 URLs)  
**Solución:** Esperar hasta mañana o solicitar aumento de cuota

### Error: "ModuleNotFoundError"
**Causa:** Dependencias no instaladas  
**Solución:** Ejecutar `pip install -r requirements_web.txt`

### El navegador no se abre
**Solución:** Abrir manualmente `http://localhost:5000`

---

## Límites de la API

| Concepto | Límite | Nota |
|----------|--------|------|
| **Cuota diaria** | 200 URLs | Por defecto (ampliable) |
| **Requests/minuto** | 600 | Máximo teórico |
| **Tamaño archivo** | 16 MB | Excel + credenciales |

---



##  Documentación Adicional

- **Manual completo:** `MANUAL_USUARIO_WEB.txt`
- **API de Google:** [Documentación oficial](https://developers.google.com/search/apis/indexing-api/v3/quickstart)
- **Search Console:** [Ayuda oficial](https://support.google.com/webmasters)

---

## Comandos Útiles

```bash
# Instalar dependencias manualmente
pip install -r requirements_web.txt

# Ejecutar aplicación directamente
python app.py

# Verificar versión de Python
python --version  # Windows
python3 --version # Linux/Mac
```

---

## Ejemplo Completo de Uso

```
1. Preparar Excel:
   ├── Pestaña "tucaramesauna.com"
   │   ├── Columna A: URLs de saunas a indexar
   │   └── Columna B: URLs duplicadas o errores
   └── Pestaña "otrodominio.com"
       └── Columna A: URLs de ese dominio

2. Iniciar aplicación:
   → Doble clic en iniciar_aplicacion.bat

3. En el navegador:
   → Subir credenciales.json
   → Subir excel_urls.xlsx
   → Seleccionar "Indexar URLs"
   → Clic en "Iniciar Procesamiento"

4. Esperar a que termine:
   → Ver progreso en tiempo real
   → Revisar estadísticas
   → Descargar reporte Excel

5. Revisar resultados:
   → Abrir el Excel descargado
   → Ver qué URLs fueron exitosas
   → Verificar en Search Console después de 24h
```

---


## Listo para Usar

1. Descarga todos los archivos
2. Ejecuta `iniciar_aplicacion.bat` (Windows) o `iniciar_aplicacion.sh` (Mac/Linux)
3. ¡Empieza a gestionar tu indexación!

---

**Versión:** 1.0  
**Fecha:** Diciembre 2025  
**Compatibilidad:** Windows 10+, macOS 10.14+, Linux


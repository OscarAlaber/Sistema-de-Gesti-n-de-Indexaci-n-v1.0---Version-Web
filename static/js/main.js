// ===================================
// Variables Globales
// ===================================
let intervalId = null;
let archivoResultado = null;

// ===================================
// Event Listeners
// ===================================
document.addEventListener('DOMContentLoaded', function() {
    // Mostrar nombre de archivo cuando se selecciona
    const credencialesInput = document.getElementById('credenciales');
    const excelInput = document.getElementById('excel');
    
    credencialesInput.addEventListener('change', function(e) {
        const fileName = e.target.files[0]?.name || 'Ningún archivo seleccionado';
        document.getElementById('credenciales-text').textContent = fileName;
    });
    
    excelInput.addEventListener('change', function(e) {
        const fileName = e.target.files[0]?.name || 'Ningún archivo seleccionado';
        document.getElementById('excel-text').textContent = fileName;
    });
    
    // Manejar envío del formulario
    const uploadForm = document.getElementById('uploadForm');
    uploadForm.addEventListener('submit', handleFormSubmit);
    
    // Botón de descarga
    const downloadBtn = document.getElementById('downloadBtn');
    downloadBtn.addEventListener('click', descargarResultado);
});

// ===================================
// Funciones Principales
// ===================================

/**
 * Maneja el envío del formulario
 */
async function handleFormSubmit(e) {
    e.preventDefault();
    
    const submitBtn = document.getElementById('submitBtn');
    const progressSection = document.getElementById('progressSection');
    
    // Deshabilitar botón
    submitBtn.disabled = true;
    submitBtn.innerHTML = '<span class="btn-icon">⏳</span><span class="btn-text">Procesando...</span>';
    
    // Mostrar sección de progreso
    progressSection.style.display = 'block';
    progressSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
    
    // Resetear estado
    resetearEstado();
    
    // Preparar datos del formulario
    const formData = new FormData(e.target);
    
    try {
        // Enviar al servidor
        const response = await fetch('/upload', {
            method: 'POST',
            body: formData
        });
        
        const result = await response.json();
        
        if (result.success) {
            mostrarMensaje('success', `✅ ${result.mensaje}. Total de dominios: ${result.total_dominios}`);
            
            // Iniciar polling del estado
            iniciarMonitoreo();
        } else {
            mostrarMensaje('error', `❌ Error: ${result.error}`);
            submitBtn.disabled = false;
            submitBtn.innerHTML = '<span class="btn-icon">🚀</span><span class="btn-text">Iniciar Procesamiento</span>';
        }
        
    } catch (error) {
        mostrarMensaje('error', `❌ Error de conexión: ${error.message}`);
        submitBtn.disabled = false;
        submitBtn.innerHTML = '<span class="btn-icon">🚀</span><span class="btn-text">Iniciar Procesamiento</span>';
    }
}

/**
 * Inicia el monitoreo del estado del procesamiento
 */
function iniciarMonitoreo() {
    // Limpiar intervalo anterior si existe
    if (intervalId) {
        clearInterval(intervalId);
    }
    
    // Consultar estado cada 500ms
    intervalId = setInterval(async () => {
        try {
            const response = await fetch('/estado');
            const estado = await response.json();
            
            actualizarUI(estado);
            
            // Si el proceso terminó, detener el polling
            if (!estado.en_proceso && estado.progreso > 0) {
                clearInterval(intervalId);
                procesarCompletado(estado);
            }
            
        } catch (error) {
            console.error('Error consultando estado:', error);
        }
    }, 500);
}

/**
 * Actualiza la interfaz con el estado actual
 */
function actualizarUI(estado) {
    // Actualizar barra de progreso
    const porcentaje = estado.total > 0 ? Math.round((estado.progreso / estado.total) * 100) : 0;
    const progressFill = document.getElementById('progressFill');
    const progressText = document.getElementById('progressText');
    const progressPercent = document.getElementById('progressPercent');
    
    progressFill.style.width = `${porcentaje}%`;
    progressText.textContent = estado.en_proceso ? 'Procesando...' : 'Completado';
    progressPercent.textContent = `${porcentaje}%`;
    
    // Actualizar URL actual
    document.getElementById('urlActual').textContent = estado.url_actual || '-';
    
    // Actualizar estadísticas
    document.getElementById('statTotal').textContent = estado.total;
    document.getElementById('statExitosas').textContent = estado.exitosas;
    document.getElementById('statFallidas').textContent = estado.fallidas;
    document.getElementById('statPendientes').textContent = Math.max(0, estado.total - estado.progreso);
    
    // Actualizar mensajes (solo los nuevos)
    const mensajesList = document.getElementById('mensajesList');
    const mensajesActuales = mensajesList.children.length;
    
    if (estado.mensajes.length > mensajesActuales) {
        const nuevosMensajes = estado.mensajes.slice(mensajesActuales);
        nuevosMensajes.forEach(mensaje => {
            const div = document.createElement('div');
            div.className = `mensaje-item ${mensaje.tipo}`;
            div.textContent = mensaje.mensaje;
            mensajesList.appendChild(div);
        });
        
        // Auto-scroll al último mensaje
        mensajesList.scrollTop = mensajesList.scrollHeight;
    }
    
    // Guardar archivo de resultado si existe
    if (estado.archivo_resultado) {
        archivoResultado = estado.archivo_resultado;
    }
}

/**
 * Maneja el estado cuando el proceso se completa
 */
function procesarCompletado(estado) {
    const submitBtn = document.getElementById('submitBtn');
    const downloadSection = document.getElementById('downloadSection');
    
    // Rehabilitar botón
    submitBtn.disabled = false;
    submitBtn.innerHTML = '<span class="btn-icon">🚀</span><span class="btn-text">Iniciar Procesamiento</span>';
    
    // Mostrar botón de descarga si hay resultado
    if (estado.completado && archivoResultado) {
        downloadSection.style.display = 'block';
        
        // Mostrar resumen final
        const tasaExito = estado.total > 0 ? ((estado.exitosas / estado.total) * 100).toFixed(2) : 0;
        
        mostrarMensaje('success', 
            `🎉 Proceso completado. ` +
            `Exitosas: ${estado.exitosas} | ` +
            `Fallidas: ${estado.fallidas} | ` +
            `Tasa de éxito: ${tasaExito}%`
        );
    }
}

/**
 * Descarga el archivo de resultados
 */
function descargarResultado() {
    if (archivoResultado) {
        window.location.href = `/descargar/${archivoResultado}`;
    }
}

/**
 * Muestra un mensaje en la lista de mensajes
 */
function mostrarMensaje(tipo, mensaje) {
    const mensajesList = document.getElementById('mensajesList');
    const div = document.createElement('div');
    div.className = `mensaje-item ${tipo}`;
    div.textContent = mensaje;
    mensajesList.appendChild(div);
    mensajesList.scrollTop = mensajesList.scrollHeight;
}

/**
 * Resetea el estado de la UI
 */
function resetearEstado() {
    // Resetear barra de progreso
    document.getElementById('progressFill').style.width = '0%';
    document.getElementById('progressText').textContent = 'Iniciando...';
    document.getElementById('progressPercent').textContent = '0%';
    
    // Resetear URL actual
    document.getElementById('urlActual').textContent = '-';
    
    // Resetear estadísticas
    document.getElementById('statTotal').textContent = '0';
    document.getElementById('statExitosas').textContent = '0';
    document.getElementById('statFallidas').textContent = '0';
    document.getElementById('statPendientes').textContent = '0';
    
    // Limpiar mensajes
    document.getElementById('mensajesList').innerHTML = '';
    
    // Ocultar botón de descarga
    document.getElementById('downloadSection').style.display = 'none';
    
    // Resetear variable de archivo
    archivoResultado = null;
}

// ===================================
// Utilidades
// ===================================

/**
 * Formatea un número con separadores de miles
 */
function formatNumber(num) {
    return num.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ",");
}

/**
 * Valida el formato de un archivo
 */
function validarArchivo(input, extensionesPermitidas) {
    const archivo = input.files[0];
    if (!archivo) return false;
    
    const extension = archivo.name.split('.').pop().toLowerCase();
    return extensionesPermitidas.includes(extension);
}

/**
 * Muestra una notificación temporal
 */
function mostrarNotificacion(mensaje, tipo = 'info') {
    // Crear elemento de notificación
    const notif = document.createElement('div');
    notif.className = `notificacion notificacion-${tipo}`;
    notif.textContent = mensaje;
    notif.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        background: white;
        padding: 15px 25px;
        border-radius: 6px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
        z-index: 9999;
        animation: slideIn 0.3s ease;
    `;
    
    document.body.appendChild(notif);
    
    // Remover después de 3 segundos
    setTimeout(() => {
        notif.style.animation = 'slideOut 0.3s ease';
        setTimeout(() => notif.remove(), 300);
    }, 3000);
}

// Agregar estilos para animaciones de notificaciones
const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from {
            transform: translateX(400px);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }
    
    @keyframes slideOut {
        from {
            transform: translateX(0);
            opacity: 1;
        }
        to {
            transform: translateX(400px);
            opacity: 0;
        }
    }
`;
document.head.appendChild(style);

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sistema de Gestión de Indexación - Google Search Console
=========================================================
Aplicación web con interfaz de usuario para gestionar la indexación
de URLs en Google Search Console sin necesidad de tocar código.

Características:
- Interfaz web intuitiva
- Subida de archivos Excel
- Gestión de credenciales
- Procesamiento de múltiples dominios
- Reportes en tiempo real
"""

from flask import Flask, render_template, request, jsonify, send_file, session
from werkzeug.utils import secure_filename
import os
import json
import pandas as pd
from datetime import datetime
import threading
import time
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import zipfile
import io

app = Flask(__name__)
app.secret_key = 'clave-secreta-indexacion-2025'  # Cambiar en producción

# Configuración
UPLOAD_FOLDER = 'uploads'
RESULTS_FOLDER = 'resultados_web'
ALLOWED_EXTENSIONS = {'xlsx', 'xls', 'json'}
MAX_FILE_SIZE = 16 * 1024 * 1024  # 16MB

# Crear directorios necesarios
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(RESULTS_FOLDER, exist_ok=True)

# Estado global del procesamiento
procesamiento_estado = {
    'en_proceso': False,
    'progreso': 0,
    'total': 0,
    'exitosas': 0,
    'fallidas': 0,
    'url_actual': '',
    'mensajes': [],
    'completado': False,
    'archivo_resultado': None
}


def allowed_file(filename):
    """Verifica si la extensión del archivo es válida"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


class GoogleIndexingAPI:
    """Clase para gestionar la API de Google Indexing"""
    
    def __init__(self, credentials_dict):
        """
        Inicializa la API con las credenciales
        
        Args:
            credentials_dict (dict): Diccionario con las credenciales de servicio
        """
        self.credentials_dict = credentials_dict
        self.service = None
        
    def authenticate(self):
        """Autentica con Google API"""
        try:
            credentials = service_account.Credentials.from_service_account_info(
                self.credentials_dict,
                scopes=['https://www.googleapis.com/auth/indexing']
            )
            self.service = build('indexing', 'v3', credentials=credentials)
            return True, "Autenticación exitosa"
        except Exception as e:
            return False, f"Error de autenticación: {str(e)}"
    
    def solicitar_indexacion(self, url, tipo="URL_UPDATED"):
        """
        Solicita la indexación de una URL
        
        Args:
            url (str): URL a indexar
            tipo (str): Tipo de operación (URL_UPDATED o URL_DELETED)
            
        Returns:
            tuple: (success, mensaje)
        """
        try:
            body = {
                "url": url,
                "type": tipo
            }
            response = self.service.urlNotifications().publish(body=body).execute()
            return True, "Indexación solicitada correctamente"
        except HttpError as e:
            error_msg = str(e)
            if "403" in error_msg:
                return False, "Error 403: Permiso denegado"
            elif "429" in error_msg:
                return False, "Error 429: Límite de cuota excedido"
            elif "400" in error_msg:
                return False, "Error 400: URL inválida"
            else:
                return False, f"Error HTTP: {error_msg}"
        except Exception as e:
            return False, f"Error: {str(e)}"


def leer_excel_multi_pestanas(filepath):
    """
    Lee un archivo Excel con múltiples pestañas
    
    Formato esperado:
    - Columna A: URLs a eliminar/retirar
    - Columna B: URLs no válidas (ignorar)
    - Cada pestaña representa un dominio diferente
    
    Args:
        filepath (str): Ruta al archivo Excel
        
    Returns:
        dict: Diccionario con {nombre_pestana: {urls_eliminar: [], urls_invalidas: []}}
    """
    try:
        excel_file = pd.ExcelFile(filepath)
        resultados = {}
        
        for sheet_name in excel_file.sheet_names:
            df = pd.read_excel(filepath, sheet_name=sheet_name, header=None)
            
            # Extraer columnas A y B
            urls_eliminar = []
            urls_invalidas = []
            
            if len(df.columns) >= 1:
                urls_eliminar = df.iloc[:, 0].dropna().tolist()
                urls_eliminar = [str(url).strip() for url in urls_eliminar if str(url).startswith('http')]
            
            if len(df.columns) >= 2:
                urls_invalidas = df.iloc[:, 1].dropna().tolist()
                urls_invalidas = [str(url).strip() for url in urls_invalidas if str(url).startswith('http')]
            
            resultados[sheet_name] = {
                'urls_eliminar': urls_eliminar,
                'urls_invalidas': urls_invalidas
            }
        
        return resultados
        
    except Exception as e:
        raise Exception(f"Error leyendo Excel: {str(e)}")


def procesar_urls(credentials_dict, excel_data, accion):
    """
    Procesa las URLs según la acción especificada
    
    Args:
        credentials_dict (dict): Credenciales de Google
        excel_data (dict): Datos del Excel organizados por pestañas
        accion (str): 'indexar', 'eliminar' o 'revisar'
    """
    global procesamiento_estado
    
    # Resetear estado
    procesamiento_estado['en_proceso'] = True
    procesamiento_estado['progreso'] = 0
    procesamiento_estado['exitosas'] = 0
    procesamiento_estado['fallidas'] = 0
    procesamiento_estado['mensajes'] = []
    procesamiento_estado['completado'] = False
    
    try:
        # Autenticar con Google
        api = GoogleIndexingAPI(credentials_dict)
        success, mensaje = api.authenticate()
        
        if not success:
            procesamiento_estado['mensajes'].append({
                'tipo': 'error',
                'mensaje': mensaje
            })
            procesamiento_estado['en_proceso'] = False
            return
        
        procesamiento_estado['mensajes'].append({
            'tipo': 'success',
            'mensaje': '✅ Autenticación exitosa'
        })
        
        # Preparar resultados
        resultados_detallados = []
        
        # Procesar cada pestaña (dominio)
        for dominio, datos in excel_data.items():
            procesamiento_estado['mensajes'].append({
                'tipo': 'info',
                'mensaje': f'📂 Procesando dominio: {dominio}'
            })
            
            # Determinar qué URLs procesar según la acción
            if accion == 'eliminar':
                urls_a_procesar = datos['urls_eliminar']
                tipo_operacion = "URL_DELETED"
            elif accion == 'indexar':
                urls_a_procesar = datos['urls_eliminar']  # Usar columna A para indexar también
                tipo_operacion = "URL_UPDATED"
            else:  # revisar
                # Para revisar, solo validamos sin enviar a la API
                urls_a_procesar = datos['urls_eliminar'] + datos['urls_invalidas']
                tipo_operacion = None
            
            # Calcular total
            procesamiento_estado['total'] += len(urls_a_procesar)
            
            # Procesar cada URL
            for url in urls_a_procesar:
                procesamiento_estado['url_actual'] = url
                
                if accion == 'revisar':
                    # Solo validar formato
                    if url.startswith('https://') or url.startswith('http://'):
                        resultado = {
                            'dominio': dominio,
                            'url': url,
                            'estado': 'Válida',
                            'mensaje': 'Formato correcto'
                        }
                        procesamiento_estado['exitosas'] += 1
                    else:
                        resultado = {
                            'dominio': dominio,
                            'url': url,
                            'estado': 'Inválida',
                            'mensaje': 'Formato incorrecto'
                        }
                        procesamiento_estado['fallidas'] += 1
                else:
                    # Enviar a Google API
                    success, mensaje = api.solicitar_indexacion(url, tipo_operacion)
                    
                    if success:
                        resultado = {
                            'dominio': dominio,
                            'url': url,
                            'estado': 'Exitosa',
                            'mensaje': mensaje
                        }
                        procesamiento_estado['exitosas'] += 1
                    else:
                        resultado = {
                            'dominio': dominio,
                            'url': url,
                            'estado': 'Fallida',
                            'mensaje': mensaje
                        }
                        procesamiento_estado['fallidas'] += 1
                
                resultados_detallados.append(resultado)
                procesamiento_estado['progreso'] += 1
                
                # Pausa para respetar límites de API
                if accion != 'revisar':
                    time.sleep(0.1)
        
        # Generar reporte Excel
        df_resultados = pd.DataFrame(resultados_detallados)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'reporte_{accion}_{timestamp}.xlsx'
        filepath = os.path.join(RESULTS_FOLDER, filename)
        df_resultados.to_excel(filepath, index=False)
        
        procesamiento_estado['archivo_resultado'] = filename
        procesamiento_estado['completado'] = True
        procesamiento_estado['mensajes'].append({
            'tipo': 'success',
            'mensaje': f'✅ Proceso completado. Reporte generado: {filename}'
        })
        
    except Exception as e:
        procesamiento_estado['mensajes'].append({
            'tipo': 'error',
            'mensaje': f'❌ Error: {str(e)}'
        })
    finally:
        procesamiento_estado['en_proceso'] = False


@app.route('/')
def index():
    """Página principal"""
    return render_template('index.html')


@app.route('/upload', methods=['POST'])
def upload_files():
    """Maneja la subida de archivos"""
    try:
        # Validar que se enviaron los archivos necesarios
        if 'credenciales' not in request.files:
            return jsonify({'success': False, 'error': 'No se proporcionó archivo de credenciales'})
        
        if 'excel' not in request.files:
            return jsonify({'success': False, 'error': 'No se proporcionó archivo Excel'})
        
        credenciales_file = request.files['credenciales']
        excel_file = request.files['excel']
        accion = request.form.get('accion', 'indexar')
        
        # Validar archivos
        if credenciales_file.filename == '':
            return jsonify({'success': False, 'error': 'No se seleccionó archivo de credenciales'})
        
        if excel_file.filename == '':
            return jsonify({'success': False, 'error': 'No se seleccionó archivo Excel'})
        
        if not allowed_file(credenciales_file.filename):
            return jsonify({'success': False, 'error': 'Formato de credenciales inválido (debe ser .json)'})
        
        if not allowed_file(excel_file.filename):
            return jsonify({'success': False, 'error': 'Formato de Excel inválido (debe ser .xlsx o .xls)'})
        
        # Guardar archivos temporalmente
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        credenciales_filename = secure_filename(f"cred_{timestamp}.json")
        credenciales_path = os.path.join(UPLOAD_FOLDER, credenciales_filename)
        credenciales_file.save(credenciales_path)
        
        excel_filename = secure_filename(f"urls_{timestamp}.xlsx")
        excel_path = os.path.join(UPLOAD_FOLDER, excel_filename)
        excel_file.save(excel_path)
        
        # Leer credenciales
        with open(credenciales_path, 'r') as f:
            credentials_dict = json.load(f)
        
        # Leer Excel
        excel_data = leer_excel_multi_pestanas(excel_path)
        
        # Iniciar procesamiento en segundo plano
        thread = threading.Thread(
            target=procesar_urls,
            args=(credentials_dict, excel_data, accion)
        )
        thread.daemon = True
        thread.start()
        
        # Limpiar archivos temporales
        os.remove(credenciales_path)
        os.remove(excel_path)
        
        return jsonify({
            'success': True,
            'mensaje': 'Procesamiento iniciado correctamente',
            'total_dominios': len(excel_data)
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


@app.route('/estado')
def obtener_estado():
    """Devuelve el estado actual del procesamiento"""
    return jsonify(procesamiento_estado)


@app.route('/descargar/<filename>')
def descargar_resultado(filename):
    """Descarga el archivo de resultados"""
    try:
        filepath = os.path.join(RESULTS_FOLDER, filename)
        return send_file(filepath, as_attachment=True)
    except Exception as e:
        return jsonify({'error': str(e)}), 404


@app.route('/plantilla-excel')
def descargar_plantilla():
    """Genera y descarga una plantilla de Excel de ejemplo"""
    try:
        # Crear Excel de ejemplo con múltiples pestañas
        output = io.BytesIO()
        
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            # Pestaña 1: Dominio ejemplo 1
            df1 = pd.DataFrame({
                'URLs a Eliminar (Columna A)': [
                    'https://ejemplo.com/pagina-1',
                    'https://ejemplo.com/pagina-2',
                    'https://ejemplo.com/articulo-antiguo'
                ],
                'URLs No Válidas (Columna B)': [
                    'https://ejemplo.com/404',
                    'https://ejemplo.com/error',
                    'https://ejemplo.com/duplicado'
                ]
            })
            df1.to_excel(writer, sheet_name='ejemplo.com', index=False)
            
            # Pestaña 2: Dominio ejemplo 2
            df2 = pd.DataFrame({
                'URLs a Eliminar (Columna A)': [
                    'https://mitienda.com/producto-1',
                    'https://mitienda.com/producto-2'
                ],
                'URLs No Válidas (Columna B)': [
                    'https://mitienda.com/agotado',
                    'https://mitienda.com/descontinuado'
                ]
            })
            df2.to_excel(writer, sheet_name='mitienda.com', index=False)
        
        output.seek(0)
        
        return send_file(
            output,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            as_attachment=True,
            download_name='plantilla_urls_indexacion.xlsx'
        )
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    print("="*70)
    print("🚀 SISTEMA DE GESTIÓN DE INDEXACIÓN - GOOGLE SEARCH CONSOLE")
    print("="*70)
    print()
    print("Servidor iniciado en: http://localhost:5000")
    print()
    print("Instrucciones:")
    print("1. Abre tu navegador en: http://localhost:5000")
    print("2. Sube tu archivo de credenciales (.json)")
    print("3. Sube tu archivo Excel con las URLs")
    print("4. Selecciona la acción a realizar")
    print("5. Haz clic en 'Procesar'")
    print()
    print("Para detener el servidor: Ctrl+C")
    print("="*70)
    print()
    
    app.run(debug=True, host='0.0.0.0', port=5000)

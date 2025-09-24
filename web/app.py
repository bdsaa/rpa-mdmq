#!/usr/bin/env python3
"""
Aplicación web Flask para el RPA de Inventarios
Permite subir archivos Excel y ejecutar el análisis de forma visual
"""

import os
import subprocess
import json
from datetime import datetime
from pathlib import Path
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, send_file
from werkzeug.utils import secure_filename
import pandas as pd

app = Flask(__name__)
app.secret_key = 'rpa_inventario_secret_key_2024'

# Configuración
UPLOAD_FOLDER = Path(__file__).parent / 'uploads'
RESULTS_FOLDER = Path(__file__).parent.parent / 'results'
DATA_FOLDER = Path(__file__).parent.parent / 'data'
ALLOWED_EXTENSIONS = {'xlsx', 'xls'}

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB max

# Crear directorios si no existen
UPLOAD_FOLDER.mkdir(exist_ok=True)
RESULTS_FOLDER.mkdir(exist_ok=True)
DATA_FOLDER.mkdir(exist_ok=True)

def allowed_file(filename):
    """Verifica si el archivo tiene una extensión permitida"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def get_excel_info(file_path):
    """Obtiene información básica del archivo Excel"""
    try:
        df = pd.read_excel(file_path)
        return {
            'filas': len(df),
            'columnas': len(df.columns),
            'columnas_nombres': list(df.columns)[:10],  # Primeras 10 columnas
            'tiene_codigo': 'CODIGO' in df.columns,
            'muestra_datos': df.head(3).to_dict('records') if len(df) > 0 else []
        }
    except Exception as e:
        return {'error': str(e)}

@app.route('/')
def index():
    """Página principal"""
    return render_template('index.html')

@app.route('/upload', methods=['GET', 'POST'])
def upload_files():
    """Página para subir archivos"""
    if request.method == 'POST':
        # Verificar que se subieron ambos archivos
        if 'inventario_actual' not in request.files or 'inventario_actualizado' not in request.files:
            flash('Debes subir ambos archivos de inventario', 'error')
            return redirect(request.url)

        file1 = request.files['inventario_actual']
        file2 = request.files['inventario_actualizado']

        # Verificar que los archivos tienen nombre
        if file1.filename == '' or file2.filename == '':
            flash('Debes seleccionar ambos archivos', 'error')
            return redirect(request.url)

        # Verificar extensiones
        if not (allowed_file(file1.filename) and allowed_file(file2.filename)):
            flash('Solo se permiten archivos Excel (.xlsx, .xls)', 'error')
            return redirect(request.url)

        try:
            # Guardar archivos
            filename1 = secure_filename(file1.filename)
            filename2 = secure_filename(file2.filename)

            # Renombrar para consistencia
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename1 = f"inventario_actual_{timestamp}.xlsx"
            filename2 = f"inventario_actualizado_{timestamp}.xlsx"

            file1_path = UPLOAD_FOLDER / filename1
            file2_path = UPLOAD_FOLDER / filename2

            file1.save(file1_path)
            file2.save(file2_path)

            # Copiar a data folder para el RPA
            data_file1 = DATA_FOLDER / 'inventario_actual.xlsx'
            data_file2 = DATA_FOLDER / 'inventario_actualizado.xlsx'

            import shutil
            shutil.copy2(file1_path, data_file1)
            shutil.copy2(file2_path, data_file2)

            # Obtener información de los archivos
            info1 = get_excel_info(file1_path)
            info2 = get_excel_info(file2_path)

            flash(f'Archivos subidos exitosamente: {filename1} y {filename2}', 'success')

            return render_template('preview.html',
                                 file1_info=info1,
                                 file2_info=info2,
                                 file1_name=filename1,
                                 file2_name=filename2)

        except Exception as e:
            flash(f'Error al subir archivos: {str(e)}', 'error')
            return redirect(request.url)

    return render_template('upload.html')

@app.route('/preview')
def preview():
    """Página de previsualización"""
    return render_template('preview.html')

@app.route('/execute', methods=['POST'])
def execute_rpa():
    """Ejecuta el RPA de análisis de inventarios"""
    try:
        # Verificar que existen los archivos de datos
        data_file1 = DATA_FOLDER / 'inventario_actual.xlsx'
        data_file2 = DATA_FOLDER / 'inventario_actualizado.xlsx'

        if not (data_file1.exists() and data_file2.exists()):
            return jsonify({
                'success': False,
                'error': 'No se encontraron archivos de inventario. Sube los archivos primero.'
            })

        # Cambiar al directorio del RPA
        rpa_dir = Path(__file__).parent.parent

        # Ejecutar Robot Framework
        cmd = [
            'robot',
            '--outputdir', str(RESULTS_FOLDER),
            '--log', 'log.html',
            '--report', 'report.html',
            '--output', 'output.xml',
            str(rpa_dir / 'tests' / 'excel_to_mongo_rpa.robot')
        ]

        result = subprocess.run(cmd,
                              capture_output=True,
                              text=True,
                              cwd=rpa_dir)

        # Verificar si se generaron los reportes
        log_file = RESULTS_FOLDER / 'log.html'
        report_file = RESULTS_FOLDER / 'report.html'

        if result.returncode == 0:
            return jsonify({
                'success': True,
                'message': 'RPA ejecutado exitosamente',
                'log_available': log_file.exists(),
                'report_available': report_file.exists(),
                'stdout': result.stdout,
                'stderr': result.stderr
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Error en la ejecución del RPA',
                'stdout': result.stdout,
                'stderr': result.stderr
            })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Error ejecutando RPA: {str(e)}'
        })

@app.route('/results')
def results():
    """Página de resultados"""
    log_file = RESULTS_FOLDER / 'log.html'
    report_file = RESULTS_FOLDER / 'report.html'

    return render_template('results.html',
                         log_available=log_file.exists(),
                         report_available=report_file.exists())

@app.route('/download/<file_type>')
def download_report(file_type):
    """Descarga reportes generados"""
    try:
        if file_type == 'log':
            file_path = RESULTS_FOLDER / 'log.html'
        elif file_type == 'report':
            file_path = RESULTS_FOLDER / 'report.html'
        elif file_type == 'output':
            file_path = RESULTS_FOLDER / 'output.xml'
        else:
            flash('Tipo de archivo no válido', 'error')
            return redirect(url_for('results'))

        if file_path.exists():
            return send_file(file_path, as_attachment=True)
        else:
            flash('Archivo no encontrado', 'error')
            return redirect(url_for('results'))

    except Exception as e:
        flash(f'Error descargando archivo: {str(e)}', 'error')
        return redirect(url_for('results'))

@app.route('/status')
def status():
    """API endpoint para verificar estado"""
    return jsonify({
        'status': 'running',
        'upload_folder_exists': UPLOAD_FOLDER.exists(),
        'data_folder_exists': DATA_FOLDER.exists(),
        'results_folder_exists': RESULTS_FOLDER.exists(),
        'files_uploaded': {
            'inventario_actual': (DATA_FOLDER / 'inventario_actual.xlsx').exists(),
            'inventario_actualizado': (DATA_FOLDER / 'inventario_actualizado.xlsx').exists()
        }
    })

@app.route('/api/mongo-status')
def mongo_status():
    """Verifica conexión a MongoDB"""
    try:
        from pymongo import MongoClient
        client = MongoClient('mongodb://localhost:27017/', serverSelectionTimeoutMS=2000)
        client.admin.command('ping')
        client.close()
        return jsonify({'connected': True, 'message': 'MongoDB conectado'})
    except Exception as e:
        return jsonify({'connected': False, 'message': f'Error: {str(e)}'})

if __name__ == '__main__':
    print("🚀 Iniciando aplicación web RPA Inventarios")
    print(f"📁 Carpeta de uploads: {UPLOAD_FOLDER}")
    print(f"📁 Carpeta de datos: {DATA_FOLDER}")
    print(f"📁 Carpeta de resultados: {RESULTS_FOLDER}")
    print("🌐 Accede a: http://localhost:5000")

    app.run(debug=True, host='0.0.0.0', port=5000)
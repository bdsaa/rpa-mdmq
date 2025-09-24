#!/usr/bin/env python3
"""
Script para crear archivos Excel de ejemplo para el RPA
"""

import pandas as pd
import numpy as np
import os
from pathlib import Path

def crear_directorio_data():
    """Crea el directorio data si no existe"""
    data_dir = Path(__file__).parent / "data"
    data_dir.mkdir(exist_ok=True)
    return data_dir

def crear_matrices_ejemplo():
    """Crea matrices de ejemplo con datos realistas"""

    print("🔧 Creando datos de ejemplo para el RPA...")

    # Configurar semilla para reproducibilidad
    np.random.seed(42)

    # Datos para matriz 1 (empleados actuales)
    n_empleados_matriz1 = 100
    matriz1_data = {
        'id': range(1, n_empleados_matriz1 + 1),
        'nombre': [f'Empleado_{i:03d}' for i in range(1, n_empleados_matriz1 + 1)],
        'email': [f'empleado{i:03d}@empresa.com' for i in range(1, n_empleados_matriz1 + 1)],
        'telefono': [f'555-{1000+i:04d}' for i in range(1, n_empleados_matriz1 + 1)],
        'departamento': np.random.choice(['Ventas', 'Marketing', 'IT', 'RRHH', 'Finanzas'], n_empleados_matriz1),
        'salario': np.random.randint(30000, 80000, n_empleados_matriz1),
        'fecha_ingreso': pd.date_range('2020-01-01', periods=n_empleados_matriz1, freq='3D')
    }

    # Datos para matriz 2 (actualizaciones de empleados)
    # Incluye empleados existentes (50-149) y algunos nuevos
    n_empleados_matriz2 = 100
    start_id = 50
    matriz2_data = {
        'id': list(range(start_id, start_id + n_empleados_matriz2)),
        'nombre': [],
        'email': [],
        'telefono': [],
        'departamento': [],
        'salario': [],
        'fecha_ingreso': []
    }

    # Llenar datos de matriz 2
    for i in range(start_id, start_id + n_empleados_matriz2):
        if i <= 100:  # Empleados existentes con posibles cambios
            matriz2_data['nombre'].append(f'Empleado_{i:03d}')
            # Algunos cambios en email (simulando actualizaciones)
            if np.random.random() < 0.1:  # 10% de cambios en email
                matriz2_data['email'].append(f'empleado{i:03d}.nuevo@empresa.com')
            else:
                matriz2_data['email'].append(f'empleado{i:03d}@empresa.com')

            # Algunos cambios en teléfono
            if np.random.random() < 0.15:  # 15% de cambios en teléfono
                matriz2_data['telefono'].append(f'555-{2000+i:04d}')
            else:
                matriz2_data['telefono'].append(f'555-{1000+i:04d}')

            # Algunos cambios de departamento
            if np.random.random() < 0.2:  # 20% de cambios de departamento
                matriz2_data['departamento'].append(np.random.choice(['Ventas', 'Marketing', 'IT', 'RRHH', 'Finanzas', 'Operaciones']))
            else:
                # Usar el mismo departamento que en matriz1 (índice i-1)
                idx_original = i - 1
                if idx_original < len(matriz1_data['departamento']):
                    matriz2_data['departamento'].append(matriz1_data['departamento'][idx_original])
                else:
                    matriz2_data['departamento'].append(np.random.choice(['Ventas', 'Marketing', 'IT', 'RRHH', 'Finanzas']))

            # Algunos aumentos de salario
            idx_original = i - 1
            if idx_original < len(matriz1_data['salario']):
                salario_base = matriz1_data['salario'][idx_original]
                if np.random.random() < 0.3:  # 30% reciben aumento
                    nuevo_salario = int(salario_base * np.random.uniform(1.05, 1.20))
                else:
                    nuevo_salario = salario_base
                matriz2_data['salario'].append(nuevo_salario)
            else:
                matriz2_data['salario'].append(np.random.randint(30000, 80000))

            # Fecha de ingreso (misma)
            if idx_original < len(matriz1_data['fecha_ingreso']):
                matriz2_data['fecha_ingreso'].append(matriz1_data['fecha_ingreso'][idx_original])
            else:
                matriz2_data['fecha_ingreso'].append(pd.Timestamp('2020-01-01') + pd.Timedelta(days=np.random.randint(0, 1000)))

        else:  # Empleados nuevos
            matriz2_data['nombre'].append(f'Nuevo_Empleado_{i:03d}')
            matriz2_data['email'].append(f'nuevo{i:03d}@empresa.com')
            matriz2_data['telefono'].append(f'555-{3000+i:04d}')
            matriz2_data['departamento'].append(np.random.choice(['Ventas', 'Marketing', 'IT', 'RRHH', 'Finanzas', 'Operaciones']))
            matriz2_data['salario'].append(np.random.randint(35000, 85000))
            matriz2_data['fecha_ingreso'].append(pd.Timestamp('2024-01-01') + pd.Timedelta(days=np.random.randint(0, 90)))

    return matriz1_data, matriz2_data

def guardar_archivos_excel(matriz1_data, matriz2_data, data_dir):
    """Guarda los datos en archivos Excel"""

    # Crear DataFrames
    df1 = pd.DataFrame(matriz1_data)
    df2 = pd.DataFrame(matriz2_data)

    # Rutas de archivos
    archivo1 = data_dir / 'matriz1.xlsx'
    archivo2 = data_dir / 'matriz2.xlsx'

    # Guardar archivos Excel
    df1.to_excel(archivo1, index=False, sheet_name='Empleados')
    df2.to_excel(archivo2, index=False, sheet_name='Empleados')

    print(f"✅ Archivo creado: {archivo1}")
    print(f"   - Registros: {len(df1)}")
    print(f"   - Columnas: {list(df1.columns)}")

    print(f"✅ Archivo creado: {archivo2}")
    print(f"   - Registros: {len(df2)}")
    print(f"   - Columnas: {list(df2.columns)}")

    # Calcular estadísticas de coincidencias
    coincidencias_esperadas = len(set(df1['id']) & set(df2['id']))
    print(f"\n📊 Estadísticas:")
    print(f"   - Empleados únicos en matriz1: {len(df1)}")
    print(f"   - Empleados únicos en matriz2: {len(df2)}")
    print(f"   - Coincidencias esperadas por ID: {coincidencias_esperadas}")

    return archivo1, archivo2

def main():
    """Función principal"""
    print("🚀 Iniciando creación de datos de ejemplo para RPA Robot Framework")

    # Crear directorio data
    data_dir = crear_directorio_data()
    print(f"📁 Directorio de datos: {data_dir}")

    # Crear matrices de ejemplo
    matriz1_data, matriz2_data = crear_matrices_ejemplo()

    # Guardar archivos
    archivo1, archivo2 = guardar_archivos_excel(matriz1_data, matriz2_data, data_dir)

    print(f"\n🎉 ¡Datos de ejemplo creados exitosamente!")
    print(f"📋 Puedes ejecutar el RPA con:")
    print(f"   robot tests/excel_to_mongo_rpa.robot")

    return True

if __name__ == "__main__":
    main()
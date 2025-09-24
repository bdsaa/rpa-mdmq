#!/usr/bin/env python3
"""
Script para crear archivos Excel de ejemplo con la estructura real del inventario de equipos
"""

import pandas as pd
import numpy as np
import os
from pathlib import Path
from datetime import datetime, timedelta

def crear_directorio_data():
    """Crea el directorio data si no existe"""
    data_dir = Path(__file__).parent / "data"
    data_dir.mkdir(exist_ok=True)
    return data_dir

def generar_datos_inventario():
    """Genera datos realistas para el inventario de equipos"""

    print("🔧 Creando inventario de equipos con estructura real...")

    np.random.seed(42)

    # Definir las columnas exactas del inventario
    columnas = [
        'CODIGO', 'EQUIPO', 'TIPO DE EQUIPO', 'OTRO TIPO DE EQUIPO', 'MARCA', 'MODELO',
        'SERIE', 'PROCESADOR', 'RAM', 'TAMAÑO DEL DISCO DURO', 'SISTEMA OPERATIVO',
        'OFIMATICA', 'FECHA DE COMPRA', 'PROVEEDOR', 'VIGENCIA TECNOLOGICA SI/NO',
        'CÉDULA', 'NOMBRES Y APELLIDOS COMPLETOS', 'DEPENDENCIA', 'DEPARTAMENTO /  UNIDAD',
        'OBSERVACIONES', 'CAMBIO IMPRESORA', 'REMITIDO MEDIANTE:', 'REMITIDO POR:', 'FECHA:'
    ]

    # Datos de referencia
    tipos_equipo = ['LAPTOP', 'DESKTOP', 'TABLET', 'MONITOR', 'IMPRESORA', 'SERVIDOR']
    marcas = ['DELL', 'HP', 'LENOVO', 'ACER', 'ASUS', 'APPLE', 'SAMSUNG']
    sistemas_operativos = ['WINDOWS 10', 'WINDOWS 11', 'UBUNTU 20.04', 'MAC OS']
    ofimatica = ['OFFICE 365', 'OFFICE 2019', 'LIBRE OFFICE', 'GOOGLE WORKSPACE']
    proveedores = ['TECH SOLUTIONS SA', 'COMPUTEC CIA LTDA', 'SISTEMAS INTEGRALES', 'IT PROVIDER']
    departamentos = ['SISTEMAS', 'CONTABILIDAD', 'RECURSOS HUMANOS', 'GERENCIA', 'VENTAS', 'OPERACIONES']
    dependencias = ['OFICINA PRINCIPAL', 'SUCURSAL NORTE', 'SUCURSAL SUR', 'BODEGA CENTRAL']

    # Generar inventario actual (100 equipos)
    n_equipos = 100

    inventario_actual = []
    for i in range(1, n_equipos + 1):
        codigo = f"EQ{i:04d}"
        tipo = np.random.choice(tipos_equipo)
        marca = np.random.choice(marcas)

        # Generar datos específicos según el tipo
        if tipo in ['LAPTOP', 'DESKTOP']:
            modelo = f"{marca}-{np.random.choice(['INSPIRON', 'PAVILION', 'THINKPAD', 'VOSTRO'])}-{np.random.randint(1000, 9999)}"
            procesador = np.random.choice(['INTEL I5-8250U', 'INTEL I7-10700', 'AMD RYZEN 5', 'INTEL I3-10100'])
            ram = np.random.choice(['8GB', '16GB', '32GB', '4GB'])
            disco = np.random.choice(['500GB HDD', '1TB HDD', '256GB SSD', '512GB SSD'])
            so = np.random.choice(sistemas_operativos)
            ofi = np.random.choice(ofimatica)
        else:
            modelo = f"{marca}-{np.random.randint(1000, 9999)}"
            procesador = 'N/A'
            ram = 'N/A'
            disco = 'N/A'
            so = 'N/A'
            ofi = 'N/A'

        # Datos del usuario
        cedula = f"{np.random.randint(1000000000, 1999999999)}"
        nombres = [
            'JUAN CARLOS RODRIGUEZ MARTINEZ', 'MARIA FERNANDA LOPEZ GARCIA',
            'CARLOS ANDRES GONZALEZ PEREZ', 'ANA LUCIA MARTINEZ TORRES',
            'LUIS MIGUEL HERNANDEZ SILVA', 'PATRICIA ELENA MORALES CASTRO',
            'DIEGO ALEXANDER VARGAS RUIZ', 'SANDRA MILENA JIMENEZ ORTIZ'
        ]
        nombre_completo = np.random.choice(nombres)
        dependencia = np.random.choice(dependencias)
        departamento = np.random.choice(departamentos)

        # Fecha de compra aleatoria en los últimos 5 años
        fecha_base = datetime.now() - timedelta(days=5*365)
        fecha_compra = fecha_base + timedelta(days=np.random.randint(0, 5*365))
        fecha_str = fecha_compra.strftime("%d/%m/%Y")

        equipo_data = {
            'CODIGO': codigo,
            'EQUIPO': f"{tipo} {marca} {modelo}",
            'TIPO DE EQUIPO': tipo,
            'OTRO TIPO DE EQUIPO': '',
            'MARCA': marca,
            'MODELO': modelo,
            'SERIE': f"SN{np.random.randint(100000, 999999)}",
            'PROCESADOR': procesador,
            'RAM': ram,
            'TAMAÑO DEL DISCO DURO': disco,
            'SISTEMA OPERATIVO': so,
            'OFIMATICA': ofi,
            'FECHA DE COMPRA': fecha_str,
            'PROVEEDOR': np.random.choice(proveedores),
            'VIGENCIA TECNOLOGICA SI/NO': np.random.choice(['SI', 'NO']),
            'CÉDULA': cedula,
            'NOMBRES Y APELLIDOS COMPLETOS': nombre_completo,
            'DEPENDENCIA': dependencia,
            'DEPARTAMENTO /  UNIDAD': departamento,
            'OBSERVACIONES': np.random.choice(['EQUIPO EN BUEN ESTADO', 'REQUIERE MANTENIMIENTO', 'FUNCIONANDO CORRECTAMENTE', '']),
            'CAMBIO IMPRESORA': np.random.choice(['', 'SI', 'NO']),
            'REMITIDO MEDIANTE:': np.random.choice(['EMAIL', 'OFICIO', 'MEMORANDO', '']),
            'REMITIDO POR:': np.random.choice(['JEFE SISTEMAS', 'COORDINADOR IT', 'ADMINISTRADOR', '']),
            'FECHA:': np.random.choice(['', fecha_str])
        }

        inventario_actual.append(equipo_data)

    # Crear inventario actualizado con algunos cambios
    inventario_actualizado = []

    # Tomar equipos del 50 al 149 (overlap de 50 equipos + 50 nuevos)
    for i in range(50, 150):
        if i <= 100:  # Equipos existentes con posibles cambios
            # Copiar datos del inventario actual
            equipo_original = inventario_actual[i-1]
            equipo_actualizado = equipo_original.copy()

            # Aplicar algunos cambios aleatorios
            if np.random.random() < 0.2:  # 20% cambio de usuario
                nombres_nuevos = [
                    'ROBERTO CARLOS MENDEZ SILVA', 'ELENA PATRICIA ROJAS GUTIERREZ',
                    'ANDRES FELIPE CASTRO MORENO', 'MONICA ALEJANDRA TORRES LOPEZ'
                ]
                equipo_actualizado['NOMBRES Y APELLIDOS COMPLETOS'] = np.random.choice(nombres_nuevos)
                equipo_actualizado['CÉDULA'] = f"{np.random.randint(1000000000, 1999999999)}"

            if np.random.random() < 0.15:  # 15% cambio de dependencia
                equipo_actualizado['DEPENDENCIA'] = np.random.choice(dependencias)
                equipo_actualizado['DEPARTAMENTO /  UNIDAD'] = np.random.choice(departamentos)

            if np.random.random() < 0.1:  # 10% cambio de RAM (upgrade)
                if equipo_actualizado['RAM'] == '4GB':
                    equipo_actualizado['RAM'] = '8GB'
                elif equipo_actualizado['RAM'] == '8GB':
                    equipo_actualizado['RAM'] = '16GB'

            if np.random.random() < 0.3:  # 30% nuevas observaciones
                equipo_actualizado['OBSERVACIONES'] = np.random.choice([
                    'EQUIPO ACTUALIZADO', 'MANTENIMIENTO REALIZADO', 'CAMBIO DE USUARIO', 'REASIGNADO'
                ])

            inventario_actualizado.append(equipo_actualizado)

        else:  # Equipos nuevos (101-149)
            codigo = f"EQ{i:04d}"
            tipo = np.random.choice(tipos_equipo)
            marca = np.random.choice(marcas)

            if tipo in ['LAPTOP', 'DESKTOP']:
                modelo = f"{marca}-{np.random.choice(['INSPIRON', 'PAVILION', 'THINKPAD', 'VOSTRO'])}-{np.random.randint(1000, 9999)}"
                procesador = np.random.choice(['INTEL I7-12700', 'INTEL I5-12400', 'AMD RYZEN 7'])
                ram = np.random.choice(['16GB', '32GB', '8GB'])
                disco = np.random.choice(['512GB SSD', '1TB SSD', '256GB SSD'])
                so = np.random.choice(['WINDOWS 11', 'UBUNTU 22.04'])
                ofi = np.random.choice(['OFFICE 365', 'GOOGLE WORKSPACE'])
            else:
                modelo = f"{marca}-{np.random.randint(1000, 9999)}"
                procesador = 'N/A'
                ram = 'N/A'
                disco = 'N/A'
                so = 'N/A'
                ofi = 'N/A'

            cedula = f"{np.random.randint(1000000000, 1999999999)}"
            nombres_nuevos = [
                'CARLOS EDUARDO PEÑA JIMENEZ', 'LAURA CATALINA SANTOS RAMOS',
                'MIGUEL ANGEL RESTREPO OSSA', 'CLAUDIA MARCELA VALENCIA RIOS'
            ]

            fecha_compra = datetime.now() - timedelta(days=np.random.randint(0, 90))
            fecha_str = fecha_compra.strftime("%d/%m/%Y")

            equipo_nuevo = {
                'CODIGO': codigo,
                'EQUIPO': f"{tipo} {marca} {modelo}",
                'TIPO DE EQUIPO': tipo,
                'OTRO TIPO DE EQUIPO': '',
                'MARCA': marca,
                'MODELO': modelo,
                'SERIE': f"SN{np.random.randint(100000, 999999)}",
                'PROCESADOR': procesador,
                'RAM': ram,
                'TAMAÑO DEL DISCO DURO': disco,
                'SISTEMA OPERATIVO': so,
                'OFIMATICA': ofi,
                'FECHA DE COMPRA': fecha_str,
                'PROVEEDOR': np.random.choice(proveedores),
                'VIGENCIA TECNOLOGICA SI/NO': 'SI',
                'CÉDULA': cedula,
                'NOMBRES Y APELLIDOS COMPLETOS': np.random.choice(nombres_nuevos),
                'DEPENDENCIA': np.random.choice(dependencias),
                'DEPARTAMENTO /  UNIDAD': np.random.choice(departamentos),
                'OBSERVACIONES': 'EQUIPO NUEVO',
                'CAMBIO IMPRESORA': '',
                'REMITIDO MEDIANTE:': 'EMAIL',
                'REMITIDO POR:': 'JEFE SISTEMAS',
                'FECHA:': fecha_str
            }

            inventario_actualizado.append(equipo_nuevo)

    return inventario_actual, inventario_actualizado

def guardar_inventarios_excel(inventario_actual, inventario_actualizado, data_dir):
    """Guarda los inventarios en archivos Excel"""

    # Crear DataFrames
    df_actual = pd.DataFrame(inventario_actual)
    df_actualizado = pd.DataFrame(inventario_actualizado)

    # Rutas de archivos
    archivo_actual = data_dir / 'inventario_actual.xlsx'
    archivo_actualizado = data_dir / 'inventario_actualizado.xlsx'

    # Guardar archivos Excel
    df_actual.to_excel(archivo_actual, index=False, sheet_name='Inventario')
    df_actualizado.to_excel(archivo_actualizado, index=False, sheet_name='Inventario')

    print(f"✅ Archivo creado: {archivo_actual}")
    print(f"   - Equipos: {len(df_actual)}")
    print(f"   - Columnas: {len(df_actual.columns)}")

    print(f"✅ Archivo creado: {archivo_actualizado}")
    print(f"   - Equipos: {len(df_actualizado)}")
    print(f"   - Columnas: {len(df_actualizado.columns)}")

    # Calcular estadísticas
    codigos_actual = set(df_actual['CODIGO'])
    codigos_actualizado = set(df_actualizado['CODIGO'])
    coincidencias = len(codigos_actual & codigos_actualizado)

    print(f"\n📊 Estadísticas del inventario:")
    print(f"   - Equipos en inventario actual: {len(df_actual)}")
    print(f"   - Equipos en inventario actualizado: {len(df_actualizado)}")
    print(f"   - Equipos coincidentes por CODIGO: {coincidencias}")
    print(f"   - Equipos solo en actual: {len(codigos_actual - codigos_actualizado)}")
    print(f"   - Equipos nuevos en actualizado: {len(codigos_actualizado - codigos_actual)}")

    return archivo_actual, archivo_actualizado

def main():
    """Función principal"""
    print("🚀 Creando inventario de equipos con estructura real")

    # Crear directorio
    data_dir = crear_directorio_data()
    print(f"📁 Directorio: {data_dir}")

    # Generar datos
    inventario_actual, inventario_actualizado = generar_datos_inventario()

    # Guardar archivos
    archivo_actual, archivo_actualizado = guardar_inventarios_excel(
        inventario_actual, inventario_actualizado, data_dir
    )

    print(f"\n🎉 ¡Inventarios creados exitosamente!")
    print(f"📋 Ejecuta el RPA con:")
    print(f"   robot tests/excel_to_mongo_rpa.robot")
    print(f"\n💡 El RPA comparará por CODIGO y verificará cambios en:")
    print(f"   - Usuario asignado (NOMBRES Y APELLIDOS COMPLETOS)")
    print(f"   - Ubicación (DEPENDENCIA, DEPARTAMENTO)")
    print(f"   - Especificaciones técnicas (MARCA, MODELO, etc.)")

if __name__ == "__main__":
    main()
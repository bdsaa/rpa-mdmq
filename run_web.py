#!/usr/bin/env python3
"""
Script para ejecutar la aplicación web del RPA de Inventarios
"""

import sys
import os
from pathlib import Path

# Agregar el directorio web al path
web_dir = Path(__file__).parent / 'web'
sys.path.insert(0, str(web_dir))

if __name__ == "__main__":
    try:
        from web.app import app

        print("🚀 Iniciando aplicación web RPA Inventarios")
        print("📁 Directorio del proyecto:", Path(__file__).parent)
        print("🌐 Accede a: http://localhost:5000")
        print("📝 Para detener: Ctrl+C")
        print("-" * 50)

        app.run(debug=True, host='0.0.0.0', port=5000)

    except ImportError as e:
        print("❌ Error: No se pueden importar las dependencias web")
        print("💡 Instala las dependencias con: pip install -r requirements.txt")
        print(f"   Error específico: {e}")
    except Exception as e:
        print(f"❌ Error inesperado: {e}")
    finally:
        print("\n👋 ¡Aplicación web cerrada!")
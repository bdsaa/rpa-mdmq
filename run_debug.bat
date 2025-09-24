@echo off
echo 🔍 Ejecutando RPA con logs detallados en consola...
echo ====================================================

python -m robot ^
  --loglevel DEBUG ^
  --console verbose ^
  --outputdir results ^
  tests/excel_to_mongo_rpa.robot

echo ====================================================
echo ✅ Ejecución completada
echo 📋 Log detallado: results/log.html
echo 📊 Reporte: results/report.html

pause
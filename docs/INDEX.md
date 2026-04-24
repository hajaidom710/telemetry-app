# iRACING TELEMETRY APP - DOCUMENTATION INDEX

## 📚 Documentación Completa

### 🚀 Getting Started

- **GETTING_STARTED.md** - Guía inicial para comenzar
- **00_START_HERE.md** - Punto de entrada recomendado
- **WINDOWS_README.md** - Instrucciones específicas para Windows

### 🏗️ Architecture & Design

- **ARCHITECTURE.md** - Visión general arquitectónica del proyecto
- **STRUCTURE.md** - Estructura de carpetas y módulos
- **BOOTSTRAP_COMPLETE.md** - Proceso de inicialización completado

### 📊 Dashboard & UI

- **DASHBOARD_GUIDE.md** - Guía de uso del dashboard
- **DASHBOARD_LAYOUT.md** - Explicación del layout del dashboard
- **DASHBOARD_UPDATE_PATTERN.md** - Patrón de actualizaciones en tiempo real
- **RICH_LAYOUT_SCROLL_FIX.md** - Solución para evitar flickering

### 🔌 iRacing SDK & Telemetry

- **IRACING_SDK_NOTES.md** - Notas sobre la integración con iRacing SDK
- **TELEMETRY_CONSUMPTION_STATUS.md** - Estado del consumo de telemetría
- **ANTI_FLICK_OPTIMIZATION.md** - Optimizaciones para evitar parpadeos

### 📖 Development

- **DEVELOPMENT.md** - Guía de desarrollo
- **LOGGING_GUIDE.md** - Sistema de logging configurado

### 📁 Subdirectorios

#### `/guides/`

Guías detalladas y tutoriales:

- Cómo configurar el entorno
- Cómo agregar nuevas características
- Debugging y troubleshooting

#### `/architecture/`

Documentación técnica de arquitectura:

- Componentes principales
- Patrones de diseño utilizados
- Decisiones arquitectónicas

#### `/technical-notes/`

Notas técnicas profundas:

- SDK internals
- Performance considerations
- Best practices

#### `/logs/`

Archivo de logs y debug outputs:

- `debug_iracing.log` - Logs de depuración
- `telemetry_test_output.txt` - Salida de tests de telemetría

#### `/tests/`

Scripts de testing y validación:

- `verify_changes.py` - Verificar cambios implementados
- `test_telemetry_client.py` - Tests del cliente
- `test_dashboard_layout.py` - Tests del layout
- `debug_iracing_object.py` - Script de debug
- Otros tests y validaciones

---

## 📋 Quick Reference

### Archivos principales en raíz del proyecto

- `main.py` - Punto de entrada de la aplicación
- `requirements.txt` - Dependencias de Python
- `README.md` - Descripción general (también en docs/)
- `pytest.ini` - Configuración de pytest
- `run.bat` / `run_debug.bat` - Scripts para ejecutar

### Estructura de carpetas

```
telemetry-app/
├── src/                          # Código fuente
│   ├── infrastructure/
│   ├── ui/
│   ├── shared/
│   └── __init__.py
├── tests/                        # Tests unitarios
├── docs/                         # DOCUMENTACIÓN CENTRALIZADA
│   ├── guides/                   # Guías y tutoriales
│   ├── architecture/             # Arquitectura
│   ├── technical-notes/          # Notas técnicas
│   ├── logs/                     # Archivos de log
│   ├── tests/                    # Scripts de testing
│   └── INDEX.md                  # Este archivo
├── config/                       # Configuración
├── .venv/                        # Virtual environment
├── main.py                       # Punto de entrada
├── README.md                     # Descripción (raíz)
└── requirements.txt              # Dependencias
```

---

## 🔍 Cómo navegar

1. **Si es la primera vez**: Comienza con `00_START_HERE.md` o `GETTING_STARTED.md`
2. **Para entender la arquitectura**: Lee `ARCHITECTURE.md` → `STRUCTURE.md`
3. **Para usar el dashboard**: Lee `DASHBOARD_GUIDE.md` → `DASHBOARD_LAYOUT.md`
4. **Para desarrollar**: Lee `DEVELOPMENT.md` → carpeta `guides/`
5. **Para debugging**: Revisa `docs/logs/` y scripts en `docs/tests/`

---

**Última actualización**: April 23, 2026
**Versión**: 1.0.0

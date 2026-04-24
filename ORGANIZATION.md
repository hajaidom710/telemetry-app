# Project Organization - Estructura del Proyecto

Este documento describe cómo está organizado el proyecto **iRACING TELEMETRY APP**.

## 📁 Estructura General

```
telemetry-app/
├── src/                              # CÓDIGO FUENTE
│   ├── infrastructure/               # Infraestructura (SDK, adapters)
│   │   └── iracing_adapter/         # Adaptador iRacing
│   │       └── telemetry_client.py  # Cliente de telemetría
│   ├── ui/                          # Interfaz de usuario
│   │   └── live_dashboard.py        # Dashboard en vivo
│   ├── shared/                      # Código compartido
│   │   └── logging_config.py        # Configuración de logging
│   └── __init__.py
│
├── tests/                            # TESTS UNITARIOS
│   ├── __init__.py
│   └── test_*.py                    # Tests del proyecto
│
├── docs/                             # 📚 DOCUMENTACIÓN CENTRALIZADA
│   ├── INDEX.md                     # Índice de documentación
│   │
│   ├── guides/                      # Guías y tutoriales
│   │   ├── README.md
│   │   ├── 00_START_HERE.md         # COMIENZA AQUÍ
│   │   ├── GETTING_STARTED.md
│   │   ├── WINDOWS_README.md
│   │   ├── DASHBOARD_GUIDE.md
│   │   ├── DASHBOARD_LAYOUT.md
│   │   ├── DASHBOARD_UPDATE_PATTERN.md
│   │   ├── ANTI_FLICK_OPTIMIZATION.md
│   │   ├── RICH_LAYOUT_SCROLL_FIX.md
│   │   ├── LOGGING_GUIDE.md
│   │   └── TELEMETRY_CONSUMPTION_STATUS.md
│   │
│   ├── architecture/                # Arquitectura y diseño
│   │   ├── README.md
│   │   ├── ARCHITECTURE.md          # Visión general
│   │   ├── STRUCTURE.md             # Estructura de módulos
│   │   ├── BOOTSTRAP_COMPLETE.md    # Inicialización
│   │   └── DEVELOPMENT.md           # Guía para desarrolladores
│   │
│   ├── technical-notes/             # Notas técnicas profundas
│   │   ├── README.md
│   │   └── IRACING_SDK_NOTES.md     # SDK internals
│   │
│   ├── logs/                        # Archivos de log
│   │   ├── README.md
│   │   ├── debug_iracing.log
│   │   └── telemetry_test_output.txt
│   │
│   └── tests/                       # Scripts de testing y debug
│       ├── README.md
│       ├── verify_changes.py        # Verificar cambios
│       ├── validate_iracing_data.py
│       ├── test_telemetry_client.py
│       ├── test_dashboard_layout.py
│       ├── test_no_scroll.py
│       ├── test_client_debug.py
│       ├── debug_iracing_object.py
│       └── explore_sessioninfo.py
│
├── config/                           # CONFIGURACIÓN
│   ├── settings.py                  # Configuración principal
│   └── constants.py                 # Constantes
│
├── main.py                           # 🎯 PUNTO DE ENTRADA
├── README.md                         # Descripción general (versión raíz)
├── requirements.txt                  # Dependencias Python
├── pytest.ini                        # Configuración pytest
├── .env.example                      # Variables de entorno ejemplo
├── .gitignore                        # Git ignore
├── run.bat                           # Script para ejecutar (Windows)
├── run_debug.bat                     # Script para ejecutar con debug
│
└── .venv/                            # Virtual environment (no versionado)
```

## 🗂️ Guía de Carpetas

### `src/` - Código Fuente

Contiene todo el código ejecutable del proyecto, organizado en capas:

- `infrastructure/`: Integraciones externas (iRacing SDK)
- `ui/`: Interfaz de usuario (Rich Dashboard)
- `shared/`: Utilidades compartidas (logging, etc.)

### `tests/` - Tests Unitarios

Tests estándar del proyecto usando pytest.

### `docs/` - 📚 DOCUMENTACIÓN CENTRALIZADA

**Toda la documentación está organizada aquí:**

#### `docs/guides/` - Guías Prácticas

Para usuarios y desarrolladores que quieren **entender y usar** el proyecto:

- Guías de inicio rápido
- Documentación del dashboard
- Solución de problemas

#### `docs/architecture/` - Documentación de Arquitectura

Para desarrolladores que quieren **contribuir o entender el diseño**:

- Visión arquitectónica
- Estructura de módulos
- Guía de desarrollo

#### `docs/technical-notes/` - Notas Técnicas

Para **deep dives** y análisis profundos:

- Internals del SDK
- Performance notes
- Análisis técnicos

#### `docs/logs/` - Archivos de Log

Logs generados durante ejecución y testing.

#### `docs/tests/` - Scripts de Testing

Scripts de validación, debugging y testing avanzado.

### `config/` - Configuración

Configuración del proyecto, constantes y settings.

## 🎯 Puntos de Entrada

### Para Usuarios

1. **Empezar**: `docs/guides/00_START_HERE.md`
2. **Usar Dashboard**: `docs/guides/DASHBOARD_GUIDE.md`
3. **Ejecutar**: `main.py` o `run.bat`

### Para Desarrolladores

1. **Entender**: `docs/architecture/ARCHITECTURE.md`
2. **Configurar**: `docs/guides/WINDOWS_README.md`
3. **Contribuir**: `docs/architecture/DEVELOPMENT.md`
4. **Verificar**: `docs/tests/verify_changes.py`

### Para Debugging

1. **Logs**: `docs/logs/debug_iracing.log`
2. **Scripts**: `docs/tests/` (debug_iracing_object.py, etc.)
3. **Tests**: `pytest docs/tests/`

## 📊 Estadísticas

### Documentación

- **11 guías** en `docs/guides/`
- **4 documentos arquitectura** en `docs/architecture/`
- **1 nota técnica** en `docs/technical-notes/`
- **2 logs** en `docs/logs/`
- **7 scripts test** en `docs/tests/`

### Código

- **3 módulos principales** en `src/`
- **6 tests** en `tests/`
- **1 punto de entrada** (`main.py`)

## 🔍 Cómo Navegar

```
¿Soy nuevo?
  → docs/guides/00_START_HERE.md

¿Quiero usar el dashboard?
  → docs/guides/DASHBOARD_GUIDE.md

¿Quiero entender la arquitectura?
  → docs/architecture/ARCHITECTURE.md

¿Necesito debuggear?
  → docs/logs/ o docs/tests/

¿Quiero contribuir?
  → docs/architecture/DEVELOPMENT.md
```

## ✅ Beneficios de esta Organización

✓ **Centralizado**: Toda la documentación en `docs/`  
✓ **Categorizado**: Por tipo (guides, architecture, technical, logs, tests)  
✓ **Descubrible**: READMEs en cada subcarpeta  
✓ **Mantenible**: Fácil de encontrar y actualizar  
✓ **Escalable**: Estructura lista para crecer

---

**Última actualización**: April 23, 2026  
**Versión**: 1.0.0 - Reorganización Completa

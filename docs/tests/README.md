# Tests - Scripts de Testing y Validación

Esta carpeta contiene todos los scripts de testing, validación y debugging del proyecto.

## 📄 Contenido

### Verification & Validation

- **verify_changes.py** - Verifica que los cambios implementados funcionan correctamente
- **validate_iracing_data.py** - Valida la conexión y datos de iRacing

### Testing

- **test_telemetry_client.py** - Tests del cliente de telemetría
- **test_dashboard_layout.py** - Tests del layout del dashboard
- **test_no_scroll.py** - Tests para verificar no-scroll behavior
- **test_client_debug.py** - Tests de debug del cliente

### Debug Scripts

- **debug_iracing_object.py** - Script para explorar el objeto iRSDK
- **explore_sessioninfo.py** - Script para explorar información de sesión

## 🧪 Cómo ejecutar los tests

### Ejecutar verificación de cambios

```bash
python docs/tests/verify_changes.py
```

### Ejecutar tests específicos

```bash
python -m pytest docs/tests/test_telemetry_client.py
python -m pytest docs/tests/test_dashboard_layout.py
```

### Ejecutar scripts de debug

```bash
python docs/tests/debug_iracing_object.py
python docs/tests/explore_sessioninfo.py
```

## 📊 Propósito de cada script

### verify_changes.py

- Verifica que los cambios de código se aplicaron correctamente
- Ejecuta tests básicos de integración
- Valida estructura y métodos

### test_telemetry_client.py

- Tests unitarios del cliente iRacing
- Validación de datos
- Tests de conexión

### test_dashboard_layout.py

- Tests del layout de Rich Library
- Validación de componentes UI
- Tests de rendering

### debug_iracing_object.py

- Explora propiedades del objeto iRSDK
- Útil para entender la estructura de datos
- Debugging de integración

---

**Nota**: Algunos tests requieren que iRacing esté ejecutándose para pasar.

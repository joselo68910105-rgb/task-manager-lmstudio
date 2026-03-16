# CLI Task Manager

Gestor de tareas simple por línea de comandos utilizando Python y SQLite.

## Características

- ✅ Crear, listar, marcar como completadas y eliminar tareas
- 🏷️ Categorías predefinidas y personalizadas (trabajo, personal, estudio, otros)
- 🔴 Prioridades con indicadores visuales (alta, media, baja)
- 📅 Soporte para fechas de vencimiento
- 💾 Persistencia automática en SQLite
- 🎨 Interfaz colorizada e intuitiva

## Requisitos

- Python 3.8+
- SQLite (incluido en la biblioteca estándar de Python)

No se requieren dependencias externas. Solo bibliotecas estándar de Python.

## Instalación

1. Descarga los archivos:
   ```bash
   git clone <repositorio>
   cd <directorio>
   ```

2. Ejecuta directamente:
   ```bash
   python task_manager.py
   ```

O hazlo ejecutable:
   ```bash
   chmod +x task_manager.py
   ./task_manager.py
   ```

## Uso

### Ver ayuda

```bash
python task_manager.py --help
```

### Comandos Disponibles

#### Agregar Tarea

```bash
python task_manager.py add "Descripción de la tarea" [opciones]
```

**Opciones:**
- `--category`, `-c`: Categoría (trabajo, personal, estudio, otros) - *default: otros*
- `--priority`, `-p`: Prioridad (baja, media, alta) - *default: media*
- `--due`, `-d`: Fecha de vencimiento en formato YYYY-MM-DD

**Ejemplos:**

```bash
# Tarea simple
python task_manager.py add "Comprar leche"

# Tarea con categoría y prioridad
python task_manager.py add "Enviar reporte" --category trabajo --priority alta

# Tarea con fecha de vencimiento
python task_manager.py add "Pagar factura" --category personal --due 2024-12-31

# Tarea completa
python task_manager.py add "Estudiar para el examen" -c estudio -p alta -d 2024-12-15
```

#### Listar Tareas

```bash
python task_manager.py list [filtros]
```

**Filtros:**
- `--category`, `-c`: Filtrar por categoría
- `--priority`, `-p`: Filtrar por prioridad
- `--pending`: Mostrar solo tareas pendientes
- `--done`: Mostrar solo tareas completadas

**Ejemplos:**

```bash
# Listar todas las tareas
python task_manager.py list

# Filtrar por categoría
python task_manager.py list --category trabajo

# Filtrar por prioridad
python task_manager.py list --priority alta

# Mostrar solo pendientes
python task_manager.py list --pending

# Mostrar solo completadas
python task_manager.py list --done

# Combinar filtros
python task_manager.py list --category trabajo --priority alta --pending
```

#### Marcar Tarea como Completada

```bash
python task_manager.py done <id>
```

**Ejemplo:**

```bash
python task_manager.py done 5
```

#### Eliminar Tarea

```bash
python task_manager.py delete <id>
```

**Ejemplo:**

```bash
python task_manager.py delete 3
```

#### Editar Tarea

```bash
python task_manager.py edit <id> --field <campo> --value <valor>
```

**Campos disponibles:**
- `title`: Título/descripción de la tarea
- `category`: Categoría (trabajo, personal, estudio, otros)
- `priority`: Prioridad (baja, media, alta)
- `due_date`: Fecha de vencimiento (YYYY-MM-DD)
- `status`: Estado (pending, done)

**Ejemplos:**

```bash
# Editar título
python task_manager.py edit 1 --field title --value "Nuevo título"

# Cambiar categoría
python task_manager.py edit 1 --field category --value trabajo

# Cambiar prioridad
python task_manager.py edit 1 --field priority --value alta

# Actualizar fecha de vencimiento
python task_manager.py edit 1 --field due_date --value 2025-01-15

# Cambiar estado manualmente
python task_manager.py edit 1 --field status --value done
```

## Indicadores Visuales

- 🔴 **Prioridad Alta**
- 🟡 **Prioridad Media**
- 🟢 **Prioridad Baja**
- ✅ **Tarea Completada**
- ⏳ **Tarea Pendiente**

## Base de Datos

Las tareas se almacenan automáticamente en un archivo SQLite llamado `tasks.db` en el mismo directorio del script.

### Estructura de la tabla `tasks`:

| Columna     | Tipo    | Descripción                              |
|-------------|---------|------------------------------------------|
| id          | INTEGER | ID único de la tarea (autoincremental)  |
| title       | TEXT    | Título/descripción de la tarea          |
| category    | TEXT    | Categoría de la tarea                    |
| priority    | TEXT    | Prioridad (baja, media, alta)            |
| status      | TEXT    | Estado (pending, done)                   |
| created_at  | TEXT    | Fecha y hora de creación                 |
| due_date    | TEXT    | Fecha de vencimiento (opcional)          |

## Ejemplos de Uso Completo

### Flujo de trabajo típico

```bash
# 1. Agregar varias tareas
python task_manager.py add "Finalizar proyecto" -c trabajo -p alta -d 2024-12-20
python task_manager.py add "Comprar supermercado" -c personal -p media
python task_manager.py add "Aprender Python" -c estudio -p alta

# 2. Ver todas las tareas pendientes
python task_manager.py list --pending

# 3. Ver tareas de trabajo con prioridad alta
python task_manager.py list --category trabajo --priority alta

# 4. Completar una tarea
python task_manager.py done 1

# 5. Ver tareas completadas
python task_manager.py list --done

# 6. Editar una tarea
python task_manager.py edit 2 --field priority --value alta

# 7. Eliminar una tarea
python task_manager.py delete 3
```

## Testing

El proyecto incluye pruebas unitarias básicas. Para ejecutarlas:

```bash
python test_task_manager.py
```

O usando el módulo unittest:

```bash
python -m unittest test_task_manager.py -v
```

### Cobertura de Tests

Las pruebas cubren:
- Inicialización de base de datos
- Creación de tareas
- Listado de tareas (con y sin filtros)
- Marcar tareas como completadas
- Eliminación de tareas
- Edición de tareas
- Manejo de errores
- Formateo y visualización

## Manejo de Errores

El Task Manager maneja varios tipos de errores:

- **ID no encontrado**: Muestra un error si intentas completar, eliminar o editar una tarea que no existe
- **Fecha inválida**: Valida el formato YYYY-MM-DD para las fechas de vencimiento
- **Filtros contradictorios**: No permite usar `--pending` y `--done` simultáneamente
- **Campos inválidos**: Valida los campos permitidos al editar tareas
- **Interrupción del usuario**: Captura Ctrl+C para salir limpiamente

## Personalización

### Cambiar ubicación de la base de datos

Puedes modificar la ruta de la base de datos en el código:

```python
# En task_manager.py, modificar:
manager = TaskManager('path/to/your/tasks.db')
```

### Añadir nuevas categorías

Edita el argumento `--category` en el parser:

```python
add_parser.add_argument('--category', '-c', default='otros',
                        choices=['trabajo', 'personal', 'estudio', 'otros', 'nueva_categoria'],
                        help='Categoría de la tarea')
```

## Arquitectura

### Componentes

- **TaskManager**: Clase principal que gestiona la base de datos y operaciones CRUD
- **Colors**: Clase con códigos ANSI para colores de terminal
- **main()**: Función que configura argparse y maneja la interfaz CLI

### Patrón de Diseño

El proyecto sigue un patrón simple de separación de responsabilidades:
- Lógica de negocio (TaskManager)
- Interfaz de usuario (argparse + main())
- Utilidades (Colors, formateo)

## Troubleshooting

### Error: "No hay módulo llamado sqlite3"

SQLite está incluido en Python estándar. Si ves este error, reinstala Python o verifica tu instalación.

### Error de permisos al escribir tasks.db

Asegúrate de tener permisos de escritura en el directorio:

```bash
chmod u+w .
```

### Los colores no se muestran correctamente

En Windows, los colores ANSI pueden no funcionar por defecto. Prueba con Windows Terminal o Git Bash.

## Contribuciones

¡Las contribuciones son bienvenidas! Si encuentras bugs o tienes sugerencias:

1. Abre un issue describiendo el problema
2. Si es un fix o feature, crea un pull request

## Licencia

Este proyecto es de código abierto y está disponible bajo la licencia MIT.

## Autor

Desarrollado como parte del proyecto CLI Task Manager.

## Roadmap

Posibles mejoras futuras:

- [ ] Búsqueda de tareas por texto
- [ ] Etiquetas múltiples por tarea
- [ ] Exportación/importación de tareas (JSON, CSV)
- [ ] Sincronización con servicios de calendar
- [ ] Modo interactivo
- [ ] Subtareas
- [ ] Historial de cambios
- [ ] Tareas recurrentes

---

**¡Disfruta organizando tus tareas! 📋✨**

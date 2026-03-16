#!/usr/bin/env python3
"""
CLI Task Manager - Gestor de Tareas por Línea de Comandos
"""

import argparse
import sqlite3
import sys
from datetime import datetime
from typing import List, Optional


# Colores para terminal
class Colors:
    RED = '\033[91m'
    YELLOW = '\033[93m'
    GREEN = '\033[92m'
    BLUE = '\033[94m'
    BOLD = '\033[1m'
    RESET = '\033[0m'


class TaskManager:
    """Gestor de tareas con persistencia en SQLite."""

    def __init__(self, db_path: str = 'tasks.db'):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        """Inicializa la base de datos y crea la tabla de tareas si no existe."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                category TEXT DEFAULT 'otros',
                priority TEXT DEFAULT 'media',
                status TEXT DEFAULT 'pending',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                due_date TEXT
            )
        ''')
        conn.commit()
        conn.close()

    def add_task(self, title: str, category: str = 'otros',
                 priority: str = 'media', due_date: Optional[str] = None) -> int:
        """Agrega una nueva tarea y retorna su ID."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO tasks (title, category, priority, due_date)
            VALUES (?, ?, ?, ?)
        ''', (title, category, priority, due_date))
        task_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return task_id

    def list_tasks(self, category: Optional[str] = None,
                   priority: Optional[str] = None,
                   status_filter: Optional[str] = None) -> List[dict]:
        """Lista tareas con filtros opcionales."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        query = 'SELECT id, title, category, priority, status, created_at, due_date FROM tasks WHERE 1=1'
        params = []

        if category:
            query += ' AND category = ?'
            params.append(category)

        if priority:
            query += ' AND priority = ?'
            params.append(priority)

        if status_filter:
            query += ' AND status = ?'
            params.append(status_filter)

        query += ' ORDER BY created_at DESC'

        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()

        tasks = []
        for row in rows:
            tasks.append({
                'id': row[0],
                'title': row[1],
                'category': row[2],
                'priority': row[3],
                'status': row[4],
                'created_at': row[5],
                'due_date': row[6]
            })

        return tasks

    def mark_done(self, task_id: int) -> bool:
        """Marca una tarea como completada."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('UPDATE tasks SET status = "done" WHERE id = ?', (task_id,))
        changes = cursor.rowcount
        conn.commit()
        conn.close()
        return changes > 0

    def delete_task(self, task_id: int) -> bool:
        """Elimina una tarea."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('DELETE FROM tasks WHERE id = ?', (task_id,))
        changes = cursor.rowcount
        conn.commit()
        conn.close()
        return changes > 0

    def edit_task(self, task_id: int, field: str, value: str) -> bool:
        """Edita un campo de una tarea."""
        valid_fields = ['title', 'category', 'priority', 'due_date', 'status']
        if field not in valid_fields:
            return False

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(f'UPDATE tasks SET {field} = ? WHERE id = ?', (value, task_id))
        changes = cursor.rowcount
        conn.commit()
        conn.close()
        return changes > 0


def get_priority_icon(priority: str) -> str:
    """Retorna el emoji de prioridad."""
    icons = {
        'alta': f'{Colors.RED}🔴{Colors.RESET}',
        'media': f'{Colors.YELLOW}🟡{Colors.RESET}',
        'baja': f'{Colors.GREEN}🟢{Colors.RESET}'
    }
    return icons.get(priority, '⚪')


def format_task(task: dict) -> str:
    """Formatea una tarea para mostrar en terminal."""
    status_icon = '✅' if task['status'] == 'done' else '⏳'
    priority_icon = get_priority_icon(task['priority'])

    due_str = ''
    if task['due_date']:
        due_str = f' | {Colors.BLUE}📅 {task["due_date"]}{Colors.RESET}'

    return (
        f'{Colors.BOLD}#{task["id"]}{Colors.RESET} '
        f'{status_icon} {task["title"]} '
        f'| {task["category"]} '
        f'{priority_icon}'
        f'{due_str}'
    )


def main():
    """Punto de entrada principal de la CLI."""
    parser = argparse.ArgumentParser(
        description='CLI Task Manager - Gestor de Tareas Simple',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )

    subparsers = parser.add_subparsers(dest='command', help='Comandos disponibles')

    # Comando: add
    add_parser = subparsers.add_parser('add', help='Agregar una nueva tarea')
    add_parser.add_argument('description', help='Descripción de la tarea')
    add_parser.add_argument('--category', '-c', default='otros',
                            choices=['trabajo', 'personal', 'estudio', 'otros'],
                            help='Categoría de la tarea')
    add_parser.add_argument('--priority', '-p', default='media',
                            choices=['baja', 'media', 'alta'],
                            help='Prioridad de la tarea')
    add_parser.add_argument('--due', '-d', help='Fecha de vencimiento (YYYY-MM-DD)')

    # Comando: list
    list_parser = subparsers.add_parser('list', help='Listar tareas')
    list_parser.add_argument('--category', '-c', help='Filtrar por categoría')
    list_parser.add_argument('--priority', '-p', help='Filtrar por prioridad')
    list_parser.add_argument('--pending', action='store_true', help='Mostrar solo pendientes')
    list_parser.add_argument('--done', action='store_true', help='Mostrar solo completadas')

    # Comando: done
    done_parser = subparsers.add_parser('done', help='Marcar tarea como completada')
    done_parser.add_argument('id', type=int, help='ID de la tarea')

    # Comando: delete
    delete_parser = subparsers.add_parser('delete', help='Eliminar una tarea')
    delete_parser.add_argument('id', type=int, help='ID de la tarea')

    # Comando: edit
    edit_parser = subparsers.add_parser('edit', help='Editar una tarea')
    edit_parser.add_argument('id', type=int, help='ID de la tarea')
    edit_parser.add_argument('--field', '-f', required=True,
                            choices=['title', 'category', 'priority', 'due_date', 'status'],
                            help='Campo a editar')
    edit_parser.add_argument('--value', '-v', required=True, help='Nuevo valor')

    args = parser.parse_args()

    # Si no se especifica ningún comando, mostrar ayuda
    if not args.command:
        parser.print_help()
        sys.exit(0)

    manager = TaskManager()

    try:
        if args.command == 'add':
            # Validar fecha si se proporciona
            if args.due:
                try:
                    datetime.strptime(args.due, '%Y-%m-%d')
                except ValueError:
                    print(f'{Colors.RED}Error: Formato de fecha inválido. Use YYYY-MM-DD{Colors.RESET}')
                    sys.exit(1)

            task_id = manager.add_task(
                title=args.description,
                category=args.category,
                priority=args.priority,
                due_date=args.due
            )
            print(f'{Colors.GREEN}✓ Tarea agregada con ID: {task_id}{Colors.RESET}')

        elif args.command == 'list':
            # Validar que no se usen --pending y --done juntos
            if args.pending and args.done:
                print(f'{Colors.RED}Error: No puedes usar --pending y --done simultáneamente{Colors.RESET}')
                sys.exit(1)

            status_filter = None
            if args.pending:
                status_filter = 'pending'
            elif args.done:
                status_filter = 'done'

            tasks = manager.list_tasks(
                category=args.category,
                priority=args.priority,
                status_filter=status_filter
            )

            if not tasks:
                print(f'{Colors.YELLOW}No hay tareas que mostrar{Colors.RESET}')
                sys.exit(0)

            print(f'\n{Colors.BOLD}📋 Tareas ({len(tasks)}){Colors.RESET}\n')
            for task in tasks:
                print(format_task(task))
            print()

        elif args.command == 'done':
            if manager.mark_done(args.id):
                print(f'{Colors.GREEN}✓ Tarea #{args.id} marcada como completada{Colors.RESET}')
            else:
                print(f'{Colors.RED}Error: No existe la tarea con ID #{args.id}{Colors.RESET}')
                sys.exit(1)

        elif args.command == 'delete':
            if manager.delete_task(args.id):
                print(f'{Colors.GREEN}✓ Tarea #{args.id} eliminada{Colors.RESET}')
            else:
                print(f'{Colors.RED}Error: No existe la tarea con ID #{args.id}{Colors.RESET}')
                sys.exit(1)

        elif args.command == 'edit':
            if manager.edit_task(args.id, args.field, args.value):
                print(f'{Colors.GREEN}✓ Tarea #{args.id} actualizada{Colors.RESET}')
            else:
                print(f'{Colors.RED}Error: No existe la tarea con ID #{args.id}{Colors.RESET}')
                sys.exit(1)

    except KeyboardInterrupt:
        print(f'\n{Colors.YELLOW}Operación cancelada por el usuario{Colors.RESET}')
        sys.exit(130)
    except Exception as e:
        print(f'{Colors.RED}Error inesperado: {e}{Colors.RESET}')
        sys.exit(1)


if __name__ == '__main__':
    main()

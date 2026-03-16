#!/usr/bin/env python3
"""
Tests unitarios para Task Manager
"""

import unittest
import sqlite3
import os
import tempfile
from datetime import datetime
from task_manager import TaskManager


class TestTaskManager(unittest.TestCase):
    """Tests para la clase TaskManager."""

    def setUp(self):
        """Configura un DB temporal para cada test."""
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        self.temp_db.close()
        self.manager = TaskManager(self.temp_db.name)

    def tearDown(self):
        """Limpia el DB temporal después de cada test."""
        if os.path.exists(self.temp_db.name):
            os.unlink(self.temp_db.name)

    def test_init_db(self):
        """Test que la base de datos se inicializa correctamente."""
        conn = sqlite3.connect(self.temp_db.name)
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='tasks'")
        result = cursor.fetchone()
        conn.close()

        self.assertIsNotNone(result)
        self.assertEqual(result[0], 'tasks')

    def test_add_task(self):
        """Test agregar una tarea."""
        task_id = self.manager.add_task(
            title='Prueba de tarea',
            category='trabajo',
            priority='alta'
        )

        self.assertIsInstance(task_id, int)
        self.assertGreater(task_id, 0)

    def test_add_task_with_defaults(self):
        """Test agregar una tarea con valores por defecto."""
        task_id = self.manager.add_task(title='Tarea simple')

        tasks = self.manager.list_tasks()
        self.assertEqual(len(tasks), 1)
        self.assertEqual(tasks[0]['category'], 'otros')
        self.assertEqual(tasks[0]['priority'], 'media')
        self.assertEqual(tasks[0]['status'], 'pending')

    def test_list_tasks_empty(self):
        """Test listar tareas cuando no hay ninguna."""
        tasks = self.manager.list_tasks()
        self.assertEqual(len(tasks), 0)

    def test_list_tasks_with_tasks(self):
        """Test listar tareas cuando hay tareas."""
        self.manager.add_task('Tarea 1', category='trabajo', priority='alta')
        self.manager.add_task('Tarea 2', category='personal', priority='baja')

        tasks = self.manager.list_tasks()
        self.assertEqual(len(tasks), 2)

    def test_list_tasks_filter_by_category(self):
        """Test filtrar tareas por categoría."""
        self.manager.add_task('Tarea 1', category='trabajo')
        self.manager.add_task('Tarea 2', category='personal')
        self.manager.add_task('Tarea 3', category='trabajo')

        tasks = self.manager.list_tasks(category='trabajo')
        self.assertEqual(len(tasks), 2)
        for task in tasks:
            self.assertEqual(task['category'], 'trabajo')

    def test_list_tasks_filter_by_priority(self):
        """Test filtrar tareas por prioridad."""
        self.manager.add_task('Tarea 1', priority='alta')
        self.manager.add_task('Tarea 2', priority='baja')
        self.manager.add_task('Tarea 3', priority='alta')

        tasks = self.manager.list_tasks(priority='alta')
        self.assertEqual(len(tasks), 2)
        for task in tasks:
            self.assertEqual(task['priority'], 'alta')

    def test_list_tasks_filter_by_status(self):
        """Test filtrar tareas por estado."""
        self.manager.add_task('Tarea 1')
        task_id = self.manager.add_task('Tarea 2')
        self.manager.mark_done(task_id)

        pending_tasks = self.manager.list_tasks(status_filter='pending')
        done_tasks = self.manager.list_tasks(status_filter='done')

        self.assertEqual(len(pending_tasks), 1)
        self.assertEqual(len(done_tasks), 1)

    def test_mark_done(self):
        """Test marcar una tarea como completada."""
        task_id = self.manager.add_task('Tarea de prueba')

        # Verificar que está pendiente
        tasks = self.manager.list_tasks(status_filter='pending')
        self.assertEqual(len(tasks), 1)

        # Marcar como completada
        result = self.manager.mark_done(task_id)
        self.assertTrue(result)

        # Verificar que ya no está pendiente
        pending_tasks = self.manager.list_tasks(status_filter='pending')
        self.assertEqual(len(pending_tasks), 0)

    def test_mark_done_nonexistent(self):
        """Test marcar como completada una tarea inexistente."""
        result = self.manager.mark_done(999)
        self.assertFalse(result)

    def test_delete_task(self):
        """Test eliminar una tarea."""
        task_id = self.manager.add_task('Tarea a eliminar')

        # Verificar que existe
        tasks = self.manager.list_tasks()
        self.assertEqual(len(tasks), 1)

        # Eliminar
        result = self.manager.delete_task(task_id)
        self.assertTrue(result)

        # Verificar que ya no existe
        tasks = self.manager.list_tasks()
        self.assertEqual(len(tasks), 0)

    def test_delete_task_nonexistent(self):
        """Test eliminar una tarea inexistente."""
        result = self.manager.delete_task(999)
        self.assertFalse(result)

    def test_edit_task_title(self):
        """Test editar el título de una tarea."""
        task_id = self.manager.add_task('Título original')

        result = self.manager.edit_task(task_id, 'title', 'Título actualizado')
        self.assertTrue(result)

        tasks = self.manager.list_tasks()
        self.assertEqual(tasks[0]['title'], 'Título actualizado')

    def test_edit_task_category(self):
        """Test editar la categoría de una tarea."""
        task_id = self.manager.add_task('Tarea', category='trabajo')

        result = self.manager.edit_task(task_id, 'category', 'personal')
        self.assertTrue(result)

        tasks = self.manager.list_tasks()
        self.assertEqual(tasks[0]['category'], 'personal')

    def test_edit_task_priority(self):
        """Test editar la prioridad de una tarea."""
        task_id = self.manager.add_task('Tarea', priority='baja')

        result = self.manager.edit_task(task_id, 'priority', 'alta')
        self.assertTrue(result)

        tasks = self.manager.list_tasks()
        self.assertEqual(tasks[0]['priority'], 'alta')

    def test_edit_task_due_date(self):
        """Test editar la fecha de vencimiento de una tarea."""
        task_id = self.manager.add_task('Tarea')

        result = self.manager.edit_task(task_id, 'due_date', '2024-12-31')
        self.assertTrue(result)

        tasks = self.manager.list_tasks()
        self.assertEqual(tasks[0]['due_date'], '2024-12-31')

    def test_edit_task_status(self):
        """Test editar el estado de una tarea."""
        task_id = self.manager.add_task('Tarea')

        result = self.manager.edit_task(task_id, 'status', 'done')
        self.assertTrue(result)

        tasks = self.manager.list_tasks()
        self.assertEqual(tasks[0]['status'], 'done')

    def test_edit_task_nonexistent(self):
        """Test editar una tarea inexistente."""
        result = self.manager.edit_task(999, 'title', 'Nuevo título')
        self.assertFalse(result)

    def test_edit_task_invalid_field(self):
        """Test editar un campo inválido."""
        task_id = self.manager.add_task('Tarea')

        result = self.manager.edit_task(task_id, 'invalid_field', 'valor')
        self.assertFalse(result)

    def test_add_task_with_due_date(self):
        """Test agregar una tarea con fecha de vencimiento."""
        task_id = self.manager.add_task(
            title='Tarea con fecha',
            due_date='2024-12-31'
        )

        tasks = self.manager.list_tasks()
        self.assertEqual(tasks[0]['due_date'], '2024-12-31')

    def test_multiple_filters(self):
        """Test usar múltiples filtros simultáneamente."""
        self.manager.add_task('Tarea 1', category='trabajo', priority='alta')
        self.manager.add_task('Tarea 2', category='trabajo', priority='baja')
        self.manager.add_task('Tarea 3', category='personal', priority='alta')

        tasks = self.manager.list_tasks(category='trabajo', priority='alta')
        self.assertEqual(len(tasks), 1)
        self.assertEqual(tasks[0]['title'], 'Tarea 1')


class TestFormatting(unittest.TestCase):
    """Tests para funciones de formateo."""

    def test_get_priority_icon(self):
        """Test obtención de iconos de prioridad."""
        from task_manager import get_priority_icon

        self.assertIn('🔴', get_priority_icon('alta'))
        self.assertIn('🟡', get_priority_icon('media'))
        self.assertIn('🟢', get_priority_icon('baja'))
        self.assertIn('⚪', get_priority_icon('invalid'))

    def test_format_task(self):
        """Test formateo de tareas."""
        from task_manager import format_task

        task = {
            'id': 1,
            'title': 'Tarea de prueba',
            'category': 'trabajo',
            'priority': 'alta',
            'status': 'pending',
            'created_at': '2024-01-01 00:00:00',
            'due_date': None
        }

        formatted = format_task(task)
        self.assertIn('#1', formatted)
        self.assertIn('Tarea de prueba', formatted)
        self.assertIn('trabajo', formatted)


if __name__ == '__main__':
    unittest.main()

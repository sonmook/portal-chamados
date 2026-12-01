"""Navega somente a cópia fictícia restaurada, em processo Django separado."""
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

if __name__ == '__main__':
    if os.environ.get('DJANGO_SETTINGS_MODULE') != 'core.settings_postgres_restore_test':
        raise SystemExit('Use o perfil exclusivo da restauração de testes.')
    import django
    django.setup()
    from django.db import connections
    from helpdesk.test_migracao_postgres import MigracaoPostgresTests

    referencias = json.loads(Path(os.environ['NEXALTRI_RESTORE_REFERENCIAS']).read_text(encoding='utf-8'))
    try:
        # Reutiliza os mesmos cenários funcionais do ensaio da origem fictícia.
        cenario = MigracaoPostgresTests('test_importa_origem_ficticia_confere_todos_os_modelos_e_navega')
        cenario.conferir_funcionalidade(referencias)
    finally:
        connections.close_all()
    print(json.dumps({'status': 'aprovado', 'navegacao_restaurada': True}))

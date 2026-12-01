"""Navegação isolada da cópia recuperada, sem alterar o banco do portal."""
import os
from pathlib import Path
import re

from django.core.exceptions import ImproperlyConfigured
from .settings_postgres_test import *  # noqa: F403

nome_restaurado = os.environ.get('NEXALTRI_RESTORE_DB', '')
if not re.fullmatch(r'nexaltri_restore_[a-z0-9_]{1,40}', nome_restaurado):
    raise ImproperlyConfigured('Configure um banco recuperado com prefixo nexaltri_restore_.')
pasta_restaurada = os.environ.get('NEXALTRI_RESTORE_MEDIA', '')
if not pasta_restaurada or not Path(pasta_restaurada).is_absolute():
    raise ImproperlyConfigured('Configure NEXALTRI_RESTORE_MEDIA com caminho absoluto.')
DATABASES = {'default': dict(DATABASES['default'], NAME=nome_restaurado)}
MEDIA_ROOT = Path(pasta_restaurada)
ALLOWED_HOSTS = ['localhost', '127.0.0.1', 'testserver']

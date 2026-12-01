"""Origem fictícia temporária do ensaio; nunca abre o SQLite da instalação."""
import os
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured
from .settings import *  # noqa: F403

diretorio_ensaio = Path(os.environ.get('NEXALTRI_ENSAIO_DIR', '')).resolve()
if not diretorio_ensaio.is_dir() or not diretorio_ensaio.name.startswith('nexaltri-ensaio-'):
    raise ImproperlyConfigured('O ensaio exige um diretório temporário próprio.')
DATABASES = {'default': {
    'ENGINE': 'django.db.backends.sqlite3',
    'NAME': diretorio_ensaio / 'origem.sqlite3',
}}
MEDIA_ROOT = diretorio_ensaio / 'origem-media'
EMAIL_BACKEND = 'django.core.mail.backends.locmem.EmailBackend'
ALLOWED_HOSTS = ['testserver', 'localhost', '127.0.0.1']

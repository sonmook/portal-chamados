"""Ambiente local isolado de testes; não configura produção nem importa dados."""
import os
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured
from .settings import *  # noqa: F403


def obrigatorio_teste(nome):
    valor = os.environ.get(nome, '').strip()
    if not valor:
        raise ImproperlyConfigured(f'Configure {nome} para o ambiente PostgreSQL de testes.')
    return valor


# Nome fixo para impedir o uso acidental deste perfil contra o banco operacional.
DATABASES = {'default': {
    'ENGINE': 'django.db.backends.postgresql',
    'NAME': 'nexaltri_test',
    'USER': obrigatorio_teste('NEXALTRI_PG_USER'),
    'PASSWORD': obrigatorio_teste('NEXALTRI_PG_PASSWORD'),
    'HOST': obrigatorio_teste('NEXALTRI_PG_HOST'),
    'PORT': os.environ.get('NEXALTRI_PG_PORT', '5432'),
    'CONN_MAX_AGE': 0,
    'OPTIONS': {'connect_timeout': 5},
    'TEST': {'NAME': 'test_nexaltri_test'},
}}
MEDIA_ROOT = Path(os.environ.get('NEXALTRI_PG_MEDIA_ROOT',
    str(BASE_DIR / 'artifacts' / 'postgres-teste' / 'media'))).resolve()
STATIC_ROOT = BASE_DIR / 'artifacts' / 'postgres-teste' / 'static'
EMAIL_BACKEND = 'django.core.mail.backends.locmem.EmailBackend'


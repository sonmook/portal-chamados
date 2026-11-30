#!/bin/sh
set -eu
python manage.py check --fail-level WARNING
# Somente nexaltri_test, definido no perfil exclusivo deste ambiente.
python manage.py migrate --noinput
exec python manage.py runserver 0.0.0.0:8000 --noreload


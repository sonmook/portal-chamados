from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from helpdesk import backups_postgres as backup


class Command(BaseCommand):
    help = 'Cria, verifica ou recupera uma cópia PostgreSQL com arquivos privados.'

    def add_arguments(self, parser):
        parser.add_argument('operacao', choices=('criar', 'verificar', 'restaurar'))
        parser.add_argument('copia', type=Path)
        parser.add_argument('--destino', type=Path)
        parser.add_argument('--banco-novo')
        parser.add_argument('--confirmar-escritores-parados', action='store_true')

    def handle(self, *args, **options):
        try:
            if options['operacao'] == 'criar':
                backup.criar_backup(settings.DATABASES['default'], settings.MEDIA_ROOT, options['copia'],
                    escritores_parados=options['confirmar_escritores_parados'])
                mensagem = 'Backup criado: dump, arquivos privados e manifesto conferidos.'
            elif options['operacao'] == 'verificar':
                backup.verificar_backup(options['copia'])
                mensagem = 'Manifesto, hashes e referências conferidos.'
            else:
                if not options['destino'] or not options['banco_novo']:
                    raise ValueError('Informe --banco-novo e --destino para uma recuperação separada.')
                r = backup.restaurar_backup(settings.DATABASES['default'], options['copia'],
                    options['banco_novo'], options['destino'])
                mensagem = f"Restauração conferida: banco {r['banco']}; arquivos em {r['media']}."
        except (ValueError, OSError) as erro:
            raise CommandError(str(erro)) from erro
        self.stdout.write(self.style.SUCCESS(mensagem))

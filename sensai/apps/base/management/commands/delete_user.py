"""
Delete a user

NOTE: Use this command only if you know what you're doing
"""
from django.core.management.base import BaseCommand
from sensai.apps.base.models import User

class Command(BaseCommand):
    help = 'Command to delete a user and all its related database records'

    def add_arguments(self, parser):
        parser.add_argument('email', type=str)

    def handle(self, *args, **options):
        email = options['email']
        try:
            user = User.objects.get(email=email)
            _, tables = user.delete()
            deleted_records = 'Deleted records: {}'.format(str(tables))
            self.stdout.write(self.style.SUCCESS(deleted_records))
        except Exception as error:
            self.stdout.write(self.style.ERROR('Error: "%s"' % str(error)))

from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand

GROUP_PERMISSIONS = {
    'Fan': [
        ('experiences', 'experience', 'view_experience'),
        ('badges', 'badge', 'view_badge'),
    ],
    'Curator':[
        ('experiences', 'experience', 'view_experience'),
        ('experiences', 'experience', 'add_experience'),
        ('experiences', 'experience', 'change_experience'),
        ('badges', 'badge', 'view_badge'),
        ('badges', 'badge', 'add_badge'),
        ('badges', 'badge', 'change_badge'),
    ],
}

class Command(BaseCommand):
    help = 'Create the user groups and assign their permissions'

    def handle(self, *args, **options):
        for group_name, permission_specs in GROUP_PERMISSIONS.items():
            group, _ = Group.objects.get_or_create(name=group_name)
            permissions = []

            for app_label, model_name, codename in permission_specs:
                permission = Permission.objects.get(
                    content_type__app_label=app_label,
                    content_type__model=model_name,
                    codename=codename
                )
                permissions.append(permission)

            group.permissions.set(permissions)
            self.stdout.write(
                self.style.SUCCESS(f"Created user group {group_name}")
            )

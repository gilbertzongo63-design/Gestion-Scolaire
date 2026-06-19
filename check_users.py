#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from users.models import User

print(f"Total des utilisateurs: {User.objects.count()}")
print("\nListe des utilisateurs:")
for user in User.objects.all():
    print(f"  - Username: {user.username}")
    print(f"    Email: {user.email}")
    print(f"    Rôle: {user.role}")
    print(f"    Prénom: {user.first_name}")
    print(f"    Nom: {user.last_name}")
    print(f"    Actif: {user.is_active}")
    print()

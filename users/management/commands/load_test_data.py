from django.core.management.base import BaseCommand
from django.db import transaction

from projects.models import Project
from users.models import User

PASSWORD = "testpass123"

USERS = [
    ("anna@example.com", "Анна", "Иванова"),
    ("boris@example.com", "Борис", "Петров"),
    ("vera@example.com", "Вера", "Сидорова"),
    ("gleb@example.com", "Глеб", "Кузнецов"),
    ("dasha@example.com", "Даша", "Смирнова"),
]

# email автора -> (название, описание, статус, участники, кому нравится)
PROJECTS = [
    ("anna@example.com", "Трекер привычек",
     "Приложение для отслеживания ежедневных привычек.", "open",
     ["boris@example.com", "vera@example.com"],
     ["boris@example.com", "gleb@example.com"]),
    ("boris@example.com", "Бот для расписания",
     "Телеграм-бот, который присылает расписание занятий.", "open",
     ["anna@example.com"], ["anna@example.com"]),
    ("vera@example.com", "Сервис заметок",
     "Минималистичные заметки с тегами и поиском.", "open",
     ["gleb@example.com"], ["dasha@example.com"]),
    ("gleb@example.com", "Игра «Змейка»",
     "Классическая змейка на Python.", "closed",
     ["dasha@example.com"], ["vera@example.com"]),
    ("dasha@example.com", "Лендинг для студии",
     "Адаптивная страница для танцевальной студии.", "open",
     ["anna@example.com", "boris@example.com"], ["anna@example.com"]),
]


class Command(BaseCommand):
    help = (
        "Создаёт тестовых пользователей и проекты "
        "(повторный запуск безопасен)."
    ),

    @transaction.atomic
    def handle(self, *args, **options):
        users = {}
        for email, name, surname in USERS:
            user, created = User.objects.get_or_create(
                email=email, defaults={"name": name, "surname": surname}
            )
            if created:
                user.set_password(PASSWORD)
                user.save()
            users[email] = user

        if not User.objects.filter(email="admin@example.com").exists():
            User.objects.create_superuser(
                "admin@example.com", "admin12345", name="Админ",
                surname="Админов"
            )

        for owner, name, description, status, members, fans in PROJECTS:
            project, created = Project.objects.get_or_create(
                owner=users[owner],
                name=name,
                defaults={"description": description, "status": status},
            )
            if not created:
                continue
            project.participants.add(users[owner],
                                     *[users[m] for m in members])
            for fan in fans:
                users[fan].favorites.add(project)

        self.stdout.write(self.style.SUCCESS(
            f"Тестовые данные готовы. Пароль пользователей: {PASSWORD}"
        ))

from django.test import TestCase
from django.urls import reverse

from projects.models import Project

from .models import User


class UserFilterTests(TestCase):
    """Фильтрация /users/list/ (вариант 1)."""

    @classmethod
    def setUpTestData(cls):
        def make(name):
            return User.objects.create_user(
                f"{name}@example.com", "pass12345", name=name, surname="Тест"
            )

        cls.me = make("me")
        cls.author_fav = make("authorfav")
        cls.author_part = make("authorpart")
        cls.fan = make("fan")
        cls.member = make("member")
        cls.stranger = make("stranger")

        fav_project = Project.objects.create(name="F", owner=cls.author_fav)
        cls.me.favorites.add(fav_project)

        part_project = Project.objects.create(name="P", owner=cls.author_part)
        part_project.participants.add(cls.me)

        my_project = Project.objects.create(name="M", owner=cls.me)
        my_project.participants.add(cls.me, cls.member)
        cls.fan.favorites.add(my_project)

        Project.objects.create(name="S", owner=cls.stranger)

    def get_users(self, filter_name=None):
        self.client.force_login(self.me)
        params = {"filter": filter_name} if filter_name else {}
        response = self.client.get(reverse("users:list"), params)
        self.assertEqual(response.status_code, 200)
        return set(response.context["participants"])

    def test_no_filter_shows_everyone(self):
        self.assertEqual(len(self.get_users()), 6)

    def test_owners_of_favorite_projects(self):
        self.assertEqual(
            self.get_users("owners-of-favorite-projects"), {self.author_fav}
        )

    def test_owners_of_participating_projects(self):
        self.assertEqual(
            self.get_users("owners-of-participating-projects"),
            {self.author_part}
        )

    def test_interested_in_my_projects(self):
        self.assertEqual(self.get_users("interested-in-my-projects"),
                         {self.fan})

    def test_participants_of_my_projects(self):
        self.assertEqual(self.get_users("participants-of-my-projects"),
                         {self.member})

    def test_guest_ignores_filter(self):
        response = self.client.get(
            reverse("users:list"), {"filter": "interested-in-my-projects"}
        )
        self.assertEqual(len(response.context["participants"]), 6)
        self.assertNotContains(response, "filter-chip")

    def test_unknown_filter_is_ignored(self):
        self.assertEqual(len(self.get_users("bogus")), 6)

    def test_pagination_keeps_filter(self):
        for i in range(12):
            user = User.objects.create_user(
                f"x{i}@example.com", "pass12345", name="X", surname="X"
            )
            self.me.favorites.add(
                Project.objects.create(name=f"X{i}", owner=user)
            )
        self.client.force_login(self.me)
        response = self.client.get(
            reverse("users:list"), {"filter": "owners-of-favorite-projects"}
        )
        self.assertContains(
            response, "filter=owners-of-favorite-projects&amp;page=2"
        )


class AuthTests(TestCase):
    def test_register_redirects_to_login_and_login_works(self):
        response = self.client.post(
            reverse("users:register"),
            {"name": "А", "surname": "Б", "email": "a@example.com",
             "password": "pass12345"},
        )
        self.assertRedirects(response, reverse("users:login"))
        response = self.client.post(
            reverse("users:login"), {"email": "a@example.com",
                                     "password": "pass12345"}
        )
        self.assertRedirects(response, reverse("projects:list"))

    def test_avatar_is_generated(self):
        user = User.objects.create_user("b@example.com", "pass12345",
                                        name="Б", surname="В")
        self.assertTrue(user.avatar)

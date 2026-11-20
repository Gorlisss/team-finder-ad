from django.test import TestCase
from django.urls import reverse

from users.models import User

from .models import Project


class FavoritesTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.owner = User.objects.create_user(
            "owner@example.com", "pass12345", name="Олег", surname="Автор"
        )
        cls.user = User.objects.create_user(
            "user@example.com", "pass12345", name="Ула", surname="Юзер"
        )
        cls.project = Project.objects.create(name="Проект", owner=cls.owner)

    def toggle_url(self):
        return reverse("projects:toggle-favorite", args=[self.project.id])

    def test_guest_cannot_toggle_favorite(self):
        response = self.client.post(self.toggle_url())
        self.assertEqual(response.status_code, 401)
        self.assertFalse(self.project.interested_users.exists())

    def test_toggle_adds_and_removes_favorite(self):
        self.client.force_login(self.user)
        response = self.client.post(self.toggle_url())
        self.assertEqual(response.json()["favorited"], True)
        self.assertTrue(self.user.favorites.filter
                        (pk=self.project.pk).exists())
        response = self.client.post(self.toggle_url())
        self.assertEqual(response.json()["favorited"], False)
        self.assertFalse(self.user.favorites.exists())

    def test_toggle_requires_post(self):
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(self.toggle_url()).status_code, 405)

    def test_favorites_page_requires_login(self):
        response = self.client.get(reverse("projects:favorites"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("users:login"), response["Location"])

    def test_favorites_page_shows_only_own_favorites(self):
        other = Project.objects.create(name="Чужой избранный",
                                       owner=self.owner)
        self.user.favorites.add(self.project)
        self.owner.favorites.add(other)
        self.client.force_login(self.user)
        response = self.client.get(reverse("projects:favorites"))
        self.assertContains(response, "Проект")
        self.assertNotContains(response, "Чужой избранный")

    def test_heart_icon_only_for_authorized(self):
        url = reverse("projects:detail", args=[self.project.id])
        marker = f'data-project-id="{self.project.id}"'
        self.assertNotContains(self.client.get(url), marker)
        self.assertNotContains(self.client.get(reverse("projects:list")),
                               marker)
        self.client.force_login(self.user)
        self.assertContains(self.client.get(url), marker)
        self.assertContains(self.client.get(reverse("projects:list")), marker)


class ProjectViewsTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.owner = User.objects.create_user(
            "owner@example.com", "pass12345", name="Олег", surname="Автор"
        )
        cls.user = User.objects.create_user(
            "user@example.com", "pass12345", name="Ула", surname="Юзер"
        )

    def test_list_is_paginated_by_12(self):
        for i in range(13):
            Project.objects.create(name=f"P{i}", owner=self.owner)
        response = self.client.get(reverse("projects:list"))
        self.assertEqual(len(response.context["projects"]), 12)
        response = self.client.get(reverse("projects:list"), {"page": 2})
        self.assertEqual(len(response.context["projects"]), 1)

    def test_create_project_adds_owner_as_participant(self):
        self.client.force_login(self.owner)
        response = self.client.post(
            reverse("projects:create"),
            {"name": "Новый", "description": "", "github_url": "",
             "status": "open"},
        )
        project = Project.objects.get(name="Новый")
        self.assertRedirects(
            response, reverse("projects:detail", args=[project.id])
        )
        self.assertEqual(project.owner, self.owner)
        self.assertIn(self.owner, project.participants.all())

    def test_only_owner_can_complete(self):
        project = Project.objects.create(name="P", owner=self.owner)
        url = reverse("projects:complete", args=[project.id])
        self.client.force_login(self.user)
        self.assertEqual(self.client.post(url).status_code, 403)
        self.client.force_login(self.owner)
        self.assertEqual(self.client.post(url).status_code, 200)
        project.refresh_from_db()
        self.assertEqual(project.status, Project.STATUS_CLOSED)

    def test_toggle_participate(self):
        project = Project.objects.create(name="P", owner=self.owner)
        url = reverse("projects:toggle-participate", args=[project.id])
        self.client.force_login(self.user)
        self.assertTrue(self.client.post(url).json()["participant"])
        self.assertFalse(self.client.post(url).json()["participant"])

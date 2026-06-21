from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from .models import Profile, profile_avatar_directory_path


class GetCookieViewTestCase(TestCase):
    def test_get_cookie_view(self):
        response = self.client.get(reverse("myauth:cookie-get"))
        self.assertContains(response, "Cookie value")


class FooBarViewTest(TestCase):
    def test_foo_bar_view(self):
        response = self.client.get(reverse("myauth:foo-bar"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.headers['content-type'], 'application/json',
        )
        expected_data = {"spam": "eggs", "foo": "bar"}
        self.assertJSONEqual(response.content, expected_data)


class ProfileViewsTest(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user("owner", password="test-password")
        self.owner_profile = Profile.objects.create(user=self.owner)
        self.other = User.objects.create_user("other", password="test-password")
        self.other_profile = Profile.objects.create(user=self.other)

    def test_avatar_path_contains_user_pk(self):
        path = profile_avatar_directory_path(self.owner_profile, "avatar.png")
        self.assertEqual(path, f"users/user_{self.owner.pk}/avatars/avatar.png")

    def test_owner_can_update_profile(self):
        self.client.force_login(self.owner)
        response = self.client.post(
            reverse("myauth:profile-update", args=[self.owner_profile.pk]),
            {"bio": "Updated", "agreement_accepted": True},
        )
        self.assertRedirects(
            response,
            reverse("myauth:user-detail", args=[self.owner.pk]),
        )
        self.owner_profile.refresh_from_db()
        self.assertEqual(self.owner_profile.bio, "Updated")

    def test_user_cannot_update_another_profile(self):
        self.client.force_login(self.other)
        response = self.client.post(
            reverse("myauth:profile-update", args=[self.owner_profile.pk]),
            {"bio": "Forbidden"},
        )
        self.assertEqual(response.status_code, 403)
        self.owner_profile.refresh_from_db()
        self.assertNotEqual(self.owner_profile.bio, "Forbidden")

    def test_staff_can_update_another_profile(self):
        self.other.is_staff = True
        self.other.save(update_fields=["is_staff"])
        self.client.force_login(self.other)
        response = self.client.post(
            reverse("myauth:profile-update", args=[self.owner_profile.pk]),
            {"bio": "Changed by staff"},
        )
        self.assertEqual(response.status_code, 302)

    def test_profile_page_hides_update_link_from_other_user(self):
        self.client.force_login(self.other)
        response = self.client.get(reverse("myauth:user-detail", args=[self.owner.pk]))
        update_url = reverse("myauth:profile-update", args=[self.owner_profile.pk])
        self.assertNotContains(response, update_url)

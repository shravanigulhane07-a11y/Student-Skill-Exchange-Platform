from django.test import TestCase
from django.contrib.auth.models import User
from django.db import connection
from .models import *
from .views import balance


class AuthenticationAndDatabaseTest(TestCase):
    password = "test-pass-123"

    def test_registration_creates_user_profile_and_logs_in(self):
        response = self.client.post("/register/", {
            "full_name": "Test Student",
            "email": "student@example.com",
            "college": "Test College",
            "department": "Computer Science",
            "password1": self.password,
            "password2": self.password,
        })
        self.assertRedirects(response, "/dashboard/")

        user = User.objects.get(username="student@example.com")
        self.assertEqual(user.email, "student@example.com")
        self.assertEqual(user.first_name, "Test Student")
        self.assertTrue(Profile.objects.filter(user=user, college="Test College").exists())
        self.assertTrue(response.wsgi_request.user.is_authenticated)

    def test_login_accepts_valid_credentials_and_rejects_invalid_credentials(self):
        user = User.objects.create_user(
            username="login@example.com",
            email="login@example.com",
            password=self.password,
        )
        Profile.objects.create(user=user, college="College", department="Science")

        response = self.client.post("/login/", {
            "username": "login@example.com",
            "password": "wrong-password",
        })
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("_auth_user_id", self.client.session)

        response = self.client.post("/login/", {
            "username": "login@example.com",
            "password": self.password,
        })
        self.assertRedirects(response, "/dashboard/")
        self.assertEqual(int(self.client.session["_auth_user_id"]), user.pk)

    def test_database_integration_creates_related_records(self):
        teacher = User.objects.create_user(username="teacher", password=self.password)
        learner = User.objects.create_user(username="learner", password=self.password)
        skill = Skill.objects.create(
            owner=teacher,
            name="Python",
            category="Programming",
            level="Intermediate",
            description="Python mentoring",
        )
        exchange = ExchangeRequest.objects.create(sender=learner, skill=skill)
        CoinTransaction.objects.create(user=teacher, amount=50, reason="Taught Python")

        exchange.refresh_from_db()
        self.assertEqual(exchange.skill.owner, teacher)
        self.assertEqual(balance(teacher), 50)
        self.assertEqual(Skill.objects.filter(owner=teacher).count(), 1)
        self.assertIn(connection.vendor, ("sqlite", "mysql"))


class FlowTest(TestCase):
    def signup(self, email):
        self.client.logout()
        self.client.post("/register/", dict(full_name=email[0], email=email, college="c", department="d", password1="pass-word-123", password2="pass-word-123"))
        return User.objects.get(username=email)

    def test_flow(self):
        a = self.signup("a@x.com")
        self.client.post("/skills/", dict(name="Python", category="Programming", level="Beginner"))
        b = self.signup("b@x.com")
        self.client.post(f"/request/{Skill.objects.get().pk}/")
        r = ExchangeRequest.objects.get()
        self.client.force_login(a)
        self.client.post(f"/request/{r.pk}/accept/")
        self.client.force_login(b)
        for _ in range(2):
            self.client.post(f"/request/{r.pk}/complete/")
        self.client.post(f"/request/{r.pk}/rate/", {"stars": 5})
        self.assertEqual((balance(a), Rating.objects.count()), (50, 1))

        self.client.force_login(a)
        lec = Lecture.objects.create(title="t", category="Other", cost=50)
        self.client.post(f"/unlock/{lec.pk}/")
        self.assertEqual(balance(a), 0)

        for u in ["", "dashboard", "skills", "explore", "requests", "coins", "leaderboard", "badges", "notifications", "profile", "profile/edit"]:
            self.assertEqual(self.client.get(f"/{u}/" if u else "/").status_code, 200, u)

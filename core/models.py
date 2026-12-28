from django.contrib.auth.models import User
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models as m

def fk(to, **kw): return m.ForeignKey(to, on_delete=m.CASCADE, **kw)
CATEGORIES = [(c, c) for c in ("Programming", "Web Development", "Database", "Graphic Design", "Photography", "Communication", "Other")]
LEVELS = [(c, c) for c in ("Beginner", "Intermediate", "Advanced")]

class Profile(m.Model):
    user = m.OneToOneField(User, on_delete=m.CASCADE)
    college = m.CharField(max_length=150, blank=True)
    department = m.CharField(max_length=100, blank=True)
    phone = m.CharField(max_length=15, blank=True)
    semester = m.PositiveSmallIntegerField(null=True, blank=True)

class Skill(m.Model):
    owner = fk(User, related_name="skills")
    name = m.CharField(max_length=100)
    category = m.CharField(max_length=30, choices=CATEGORIES)
    level = m.CharField(max_length=30, choices=LEVELS)
    description = m.TextField(blank=True)
    def __str__(self): return self.name

class ExchangeRequest(m.Model):
    sender = fk(User, related_name="sent")
    skill = fk(Skill)  # receiver is skill.owner
    status = m.CharField(max_length=20, default="Pending")
    created = m.DateTimeField(auto_now_add=True)

class Rating(m.Model):
    request = m.OneToOneField(ExchangeRequest, on_delete=m.CASCADE)
    stars = m.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    review = m.TextField(blank=True)

class CoinTransaction(m.Model):
    user = fk(User, related_name="coins")
    amount = m.IntegerField()  # positive = earned, negative = spent
    reason = m.CharField(max_length=150)
    created = m.DateTimeField(auto_now_add=True)

class Lecture(m.Model):
    title = m.CharField(max_length=150)
    description = m.TextField(blank=True)
    link = m.URLField(blank=True)
    category = m.CharField(max_length=30, choices=CATEGORIES)
    cost = m.PositiveIntegerField()
    unlocked_by = m.ManyToManyField(User, blank=True, related_name="lectures")
    def __str__(self): return self.title

class Notification(m.Model):
    user = fk(User, null=True, blank=True, help_text="Leave empty to announce to everyone")
    text = m.CharField(max_length=250)
    created = m.DateTimeField(auto_now_add=True)

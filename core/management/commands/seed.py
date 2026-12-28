from django.core.management.base import BaseCommand
from core.models import Lecture
class Command(BaseCommand):
    def handle(self, *a, **k):
        for t, c, cost in [("HTML Basics", "Web Development", 50), ("CSS Complete Course", "Web Development", 100),
                           ("Python Programming", "Programming", 200), ("Web Development Special", "Web Development", 500)]:
            Lecture.objects.get_or_create(title=t, defaults={"category": c, "cost": cost})

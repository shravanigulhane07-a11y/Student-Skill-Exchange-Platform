from django import forms
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required as auth
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.db import transaction
from django.db.models import Q, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from .models import *

class Register(UserCreationForm):
    full_name = forms.CharField(max_length=100)
    email = forms.EmailField()
    college = forms.CharField(max_length=150)
    department = forms.CharField(max_length=100)
    class Meta:
        model = User
        fields = ["full_name", "email", "college", "department"]
    def clean_email(self):
        e = self.cleaned_data["email"].lower()
        if User.objects.filter(username=e).exists():
            raise forms.ValidationError("Email already registered.")
        return e

SkillForm = forms.modelform_factory(Skill, fields=["name", "category", "level", "description"])
ProfileForm = forms.modelform_factory(Profile, fields=["college", "department", "phone", "semester"])
RatingForm = forms.modelform_factory(Rating, fields=["stars", "review"])

def page(request, name, **ctx): return render(request, f"{name}.html", ctx)
def note(user, text): Notification.objects.create(user=user, text=text)
def balance(user): return user.coins.aggregate(s=Sum("amount"))["s"] or 0
def ranking():
    return User.objects.filter(is_staff=False).annotate(earned=Sum("coins__amount", filter=Q(coins__amount__gt=0), default=0)).order_by("-earned", "id")

def register(request):
    f = Register(request.POST or None)
    if f.is_valid():
        d = f.cleaned_data
        with transaction.atomic():
            u = f.save(commit=False)
            u.username, u.email, u.first_name = d["email"], d["email"], d["full_name"]
            u.save()
            Profile.objects.create(user=u, college=d["college"], department=d["department"])
        login(request, u)
        return redirect("dashboard")
    return page(request, "form", form=f, title="Register")

@auth
def dashboard(request): return page(request, "dashboard")

@auth
def skills(request):
    f = SkillForm(request.POST or None)
    if f.is_valid():
        f.instance.owner = request.user
        f.save()
        return redirect("skills")
    return page(request, "skills", form=f, skills=request.user.skills.all())

@auth
def explore(request):
    q, cat = request.GET.get("q", ""), request.GET.get("category", "")
    found = Skill.objects.exclude(owner=request.user).filter(name__icontains=q).select_related("owner")
    if cat: found = found.filter(category=cat)
    return page(request, "explore", skills=found, categories=CATEGORIES, q=q, cat=cat)

@auth
@require_POST
def send_request(request, pk):
    s = get_object_or_404(Skill.objects.exclude(owner=request.user), pk=pk)
    _, new = ExchangeRequest.objects.get_or_create(sender=request.user, skill=s, status="Pending")
    if new: note(s.owner, f"{request.user.first_name} wants to learn {s.name}.")
    messages.success(request, "Request sent." if new else "Already pending.")
    return redirect("requests")

@auth
def requests(request):
    base = ExchangeRequest.objects.select_related("sender", "skill__owner", "rating").order_by("-created")
    return page(request, "requests", received=base.filter(skill__owner=request.user), sent=base.filter(sender=request.user), stars=range(1, 6))

@auth
@require_POST
def act(request, pk, action):
    r = get_object_or_404(ExchangeRequest, pk=pk)
    teacher, learner = r.skill.owner, r.sender
    if action in ("accept", "reject") and request.user == teacher:
        status = "Accepted" if action == "accept" else "Rejected"
        if ExchangeRequest.objects.filter(pk=pk, status="Pending").update(status=status):
            note(learner, f"Your {r.skill.name} request was {status.lower()}.")
    elif action == "complete" and request.user == learner:
        with transaction.atomic():  # the status filter stops coins being paid twice
            if ExchangeRequest.objects.filter(pk=pk, status="Accepted").update(status="Completed"):
                CoinTransaction.objects.create(user=teacher, amount=50, reason=f"Taught {r.skill.name}")
                note(teacher, f"You earned 50 coins for teaching {r.skill.name}.")
    elif action == "rate" and request.user == learner and r.status == "Completed" and not Rating.objects.filter(request=r).exists():
        f = RatingForm(request.POST, instance=Rating(request=r))
        if f.is_valid(): f.save()
    return redirect("requests")

@auth
def coins(request):
    return page(request, "coins", balance=balance(request.user), history=request.user.coins.order_by("-created"), lectures=Lecture.objects.all(), mine=request.user.lectures.all())

@auth
@require_POST
def unlock(request, pk):
    lec = get_object_or_404(Lecture, pk=pk)
    with transaction.atomic():
        User.objects.select_for_update().get(pk=request.user.pk)
        if not lec.unlocked_by.filter(pk=request.user.pk).exists():
            if balance(request.user) < lec.cost:
                messages.error(request, "Not enough coins.")
            else:
                lec.unlocked_by.add(request.user)
                CoinTransaction.objects.create(user=request.user, amount=-lec.cost, reason=f"Unlocked {lec.title}")
    return redirect("coins")

@auth
def leaderboard(request): return page(request, "leaderboard", top=ranking()[:10])

@auth
def badges(request):
    u = request.user
    done = ExchangeRequest.objects.filter(Q(sender=u) | Q(skill__owner=u), status="Completed").count()
    has = lambda *c: u.skills.filter(category__in=c).exists()
    top = any(x == u and x.earned for x in ranking()[:3])
    return page(request, "badges", badges=[("🌱 Beginner", True), ("💻 Coding Expert", has("Programming")),
        ("🎨 Creative Designer", has("Graphic Design", "Photography")), ("🏆 Skill Master (10 exchanges)", done >= 10), ("⭐ Top Performer (top 3)", top)])

@auth
def notifications(request):
    items = Notification.objects.filter(Q(user=request.user) | Q(user=None)).order_by("-created")
    return page(request, "notifications", items=items)

@auth
def profile(request):
    p, _ = Profile.objects.get_or_create(user=request.user)
    return page(request, "profile", p=p, balance=balance(request.user))

@auth
def edit_profile(request):
    p, _ = Profile.objects.get_or_create(user=request.user)
    f = ProfileForm(request.POST or None, instance=p)
    if f.is_valid():
        f.save()
        return redirect("profile")
    return page(request, "form", form=f, title="Edit Profile")

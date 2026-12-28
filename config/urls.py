from django.contrib import admin
from django.contrib.auth import views as auth
from django.urls import path
from core import views as v
urlpatterns = [
    path("admin/", admin.site.urls),
    path("", v.page, {"name": "index"}, name="home"),
    path("login/", auth.LoginView.as_view(template_name="form.html", extra_context={"title": "Login"}), name="login"),
    path("logout/", auth.LogoutView.as_view(), name="logout"),
    path("register/", v.register, name="register"),
    path("profile/edit/", v.edit_profile, name="edit_profile"),
    path("request/<int:pk>/", v.send_request, name="send_request"),
    path("request/<int:pk>/<str:action>/", v.act, name="act"),
    path("unlock/<int:pk>/", v.unlock, name="unlock"),
] + [path(f"{n}/", getattr(v, n), name=n) for n in
     ("dashboard", "skills", "explore", "requests", "coins", "leaderboard", "badges", "notifications", "profile")]

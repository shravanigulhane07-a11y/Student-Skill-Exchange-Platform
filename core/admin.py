from django.contrib import admin
from . import models as m
admin.site.register([m.Profile, m.Skill, m.ExchangeRequest, m.Rating, m.CoinTransaction, m.Lecture, m.Notification])

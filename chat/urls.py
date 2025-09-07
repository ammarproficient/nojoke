from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name="home"),
    path("search-users/", views.search_users, name="search_users"),
    path("conversation/<int:user_id>/", views.get_conversation, name="conversation"),

]

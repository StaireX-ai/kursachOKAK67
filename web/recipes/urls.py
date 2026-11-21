from django.urls import path
from recipes import views

urlpatterns = [
    path("", views.catalog, name="catalog"),
    path("login/", views.login, name="login"),
    path("register/", views.register, name="register"),
    path("logout/", views.logout, name="logout"),
    path("version/", views.version, name="version"),
    path("recipes/new/", views.editor, name="new"),
    path("recipes/<int:oid>/", views.detail, name="detail"),
    path("recipes/<int:oid>/edit/", views.editor, name="edit"),
    path("recipes/<int:oid>/delete/", views.delete_recipe, name="delete"),
    path("recipes/<int:oid>/export/<str:kind>/", views.export, name="export"),
    path("moderation/", views.moderation, name="moderation"),
    path("references/", views.references, name="references"),
    path("converter/", views.converter, name="converter"),
    path("media/<path:name>", views.media, name="media"),
]

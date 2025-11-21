from django.apps import AppConfig

class UiConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "ui"
    verbose_name = "Interfaz de Usuario (UI)"

#Esto no cambia el comportamiento del código, pero sí cambia 
# cómo aparece tu app en el panel de administración de Django.
#verbose_name = "Interfaz de Usuario (UI)"
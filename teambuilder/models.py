import os
import random
import unicodedata
from datetime import timedelta
from io import BytesIO
from PIL import Image
from django.contrib.auth.models import User
from django.core.files.base import ContentFile
from django.core.files.storage import FileSystemStorage
from django.db import models
from django.utils import timezone


# --- STORAGE PERSONALIZADO ---
class OverwriteStorage(FileSystemStorage):

    def get_available_name(self, name, max_length=None):
        # Si el archivo ya existe, lo elimina para que se reemplace
        if self.exists(name):
            try:
                os.remove(self.path(name))
            except OSError:
                pass
        return super().get_available_name(name, max_length)


# --- FUNCIONES DE RUTA ---
def agent_image_path(instance, filename):
    """Genera la ruta de imagen basada en el nombre del agente.

    Ejemplo: "Von Lycaon" → "agents/von_lycaon.jpg"
    """
    # Normalizar nombre del agente
    name = instance.name.lower()
    name = unicodedata.normalize("NFKD", name)
    name = name.encode("ascii", "ignore").decode("ascii")
    name = name.replace(" ", "_")
    # Eliminar caracteres que no sean letras, números o guiones bajos
    name = "".join(c for c in name if c.isalnum() or c == "_")

    return f"agents/{name}.jpg"


# --- MODELOS ---
class Faction(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name


class Attribute(models.Model):
    name = models.CharField(max_length=50, unique=True)
    icon = models.CharField(
        max_length=100,
        blank=True,
        default="",
        help_text="Nombre del archivo del icono en media/icons/, ej: fire.png",
    )


    def __str__(self):
        return self.name


class Specialty(models.Model):
    name = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.name


class Agent(models.Model):
    RANK_CHOICES = [
        ("S", "S"),
        ("A", "A"),
    ]
    name = models.CharField(max_length=100)
    rank = models.CharField(max_length=1, choices=RANK_CHOICES)
    faction = models.ForeignKey(
        Faction, on_delete=models.CASCADE, related_name="agents"
    )
    attribute = models.ForeignKey(
        Attribute, on_delete=models.CASCADE, related_name="agents"
    )
    specialty = models.ForeignKey(
        Specialty, on_delete=models.CASCADE, related_name="agents"
    )

    # Uso del almacenamiento personalizado
    image = models.ImageField(
        upload_to=agent_image_path, storage=OverwriteStorage(),
        blank=True, default=''
    )

    image_url = models.URLField(blank=True, default='')
    additional_ability_requirements = models.JSONField(
        default=list,
        blank=True,
        help_text='Lista de condiciones para activar la Additional Ability, ej: ["same_faction", "same_attribute"]',
    )
    ability_description = models.CharField(
        max_length=300,
        blank=True,
        default="",
        help_text='Descripción corta de qué hace el buff, ej: "+Regeneración de Energía"',
    )

    def __str__(self):
        return f"{self.name} ({self.rank})"

    def save(self, *args, **kwargs):
        # 1. Detectar si hay una imagen nueva en memoria y evitar recursividad
        if self.image and hasattr(self.image, "file") and not getattr(self, '_processing_image', False):
            try:
                self._processing_image = True 
                
                # Abrir la imagen subida desde el admin
                img = Image.open(self.image)

                # Convertir a RGB (necesario para JPEG si viene de un PNG con transparencia)
                if img.mode != "RGB":
                    img = img.convert("RGB")

                # Crear el buffer en memoria
                buffer = BytesIO()
                img.save(buffer, format="JPEG", quality=90)
                buffer.seek(0)

                # ASIGNACIÓN DIRECTA AL ARCHIVO EN MEMORIA
                # Al hacer esto, NO llamamos a self.image.save(), sino que alteramos el archivo original.
                # Esto garantiza que Django use 'agent_image_path' y escriba en 'media/agents/' de verdad.
                current_filename = os.path.basename(self.image.name)
                clean_filename = os.path.splitext(current_filename)[0] + ".jpg"
                
                self.image.file = ContentFile(buffer.read())
                self.image.name = clean_filename

            except Exception as e:
                print(f"Error crítico al procesar y convertir la imagen a JPG: {e}")
            finally:
                # Limpiar la bandera de procesamiento
                if hasattr(self, '_processing_image'):
                    del self._processing_image

        # 2. Dejar que Django ejecute el guardado normal en base de datos y Almacenamiento (Disco)
        super().save(*args, **kwargs)


class UserCharacter(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="inventory")
    agent = models.ForeignKey(Agent, on_delete=models.CASCADE)
    owned = models.BooleanField(default=False)

    class Meta:
        unique_together = ("user", "agent")

    def __str__(self):
        status = "Owned" if self.owned else "Not Owned"
        return f"{self.user.username} - {self.agent.name} ({status})"


class Team(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="saved_teams")
    name = models.CharField(max_length=100)
    agents = models.ManyToManyField(Agent, related_name="teams")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} (by {self.user.username})"

# ── NUEVO: Backend de autenticación dentro de models.py ──
from django.contrib.auth.backends import ModelBackend
from django.contrib.auth import get_user_model

class EmailOrUsernameBackend(ModelBackend):
    def authenticate(self, request, username=None, password=None, **kwargs):
        User = get_user_model()
        try:
            if '@' in (username or ''):
                user = User.objects.get(email__iexact=username)
            else:
                user = User.objects.get(username__iexact=username)
        except User.DoesNotExist:
            return None
            
        if user.check_password(password) and self.user_can_authenticate(user):
            return user
        return None


# ── MODELO OTP: Códigos de verificación por correo ──────────────────
class EmailOTP(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='otp_codes')
    code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)

    def is_valid(self):
        """El código expira después de 10 minutos."""
        return timezone.now() <= self.created_at + timedelta(minutes=10)

    @classmethod
    def generate_code(cls, user):
        """Elimina códigos anteriores del usuario y crea uno nuevo de 6 dígitos."""
        cls.objects.filter(user=user).delete()
        code = str(random.randint(100000, 999999))
        return cls.objects.create(user=user, code=code)

    def __str__(self):
        return f"OTP {self.code} → {self.user.username}"

# =====================================================================

## =====================================================================
## INTERRUPTOR TEMPORAL DE IMÁGENES (Bórralo completo cuando confirmes)
## =====================================================================
#from django.db.models.fields.files import FieldFile
#
## CAMBIA ESTO: True para activar imágenes, False para #apagarlas por completo
#MOSTRAR_IMAGENES_TEST = False  
#
#if not MOSTRAR_IMAGENES_TEST:
#    # 1. Fuerza a que {% if agent.image %} siempre evalúe #como FALSO en los templates
#    FieldFile.__bool__ = lambda self: False
#    
#    # 2. Si el template usa directamente {{ agent.image }}, #devuelve un string vacío
#    FieldFile.__str__ = lambda self: ""
#    
#    # 3. Si el template usa {{ agent.image.url }}, devuelve #una ruta rota o vacía
#    @property
#    def ruta_falsa(self):
#        return "" # Puedes cambiar por "#" si prefieres que #no busque nada
#    FieldFile.url = ruta_falsa
# =====================================================================
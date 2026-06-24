from django.db import models
from django.contrib.auth.models import User

class Faction(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name

class Attribute(models.Model):
    name = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.name

class Specialty(models.Model):
    name = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.name

class Agent(models.Model):
    RANK_CHOICES = [
        ('S', 'S'),
        ('A', 'A'),
    ]
    name = models.CharField(max_length=100)
    rank = models.CharField(max_length=1, choices=RANK_CHOICES)
    faction = models.ForeignKey(Faction, on_delete=models.CASCADE, related_name='agents')
    attribute = models.ForeignKey(Attribute, on_delete=models.CASCADE, related_name='agents')
    specialty = models.ForeignKey(Specialty, on_delete=models.CASCADE, related_name='agents')
    image = models.ImageField(upload_to='agents/', blank=True, null=True)

    def __str__(self):
        return f"{self.name} ({self.rank})"

class UserCharacter(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='inventory')
    agent = models.ForeignKey(Agent, on_delete=models.CASCADE)
    owned = models.BooleanField(default=False)

    class Meta:
        unique_together = ('user', 'agent')

    def __str__(self):
        status = "Owned" if self.owned else "Not Owned"
        return f"{self.user.username} - {self.agent.name} ({status})"

class Team(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='saved_teams')
    name = models.CharField(max_length=100)
    agents = models.ManyToManyField(Agent, related_name='teams')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} (by {self.user.username})"


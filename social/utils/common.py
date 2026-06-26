from  django.db import models
from django.contrib.auth.tokens import PasswordResetTokenGenerator
class Common(models.Model):
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True

def generate_token(user):
    token = PasswordResetTokenGenerator().make_token(user)
    return token
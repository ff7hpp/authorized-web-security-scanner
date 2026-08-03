from __future__ import annotations

import uuid

from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Minimal custom user foundation for the first migration."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

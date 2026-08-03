"""Abstract model conventions shared by future domain apps."""

from __future__ import annotations

from django.db import models

from common.identifiers import new_uuid


class UUIDPrimaryKeyModel(models.Model):
    """Abstract model with a non-sequential public identifier."""

    id = models.UUIDField(primary_key=True, default=new_uuid, editable=False)

    class Meta:
        abstract = True


class TimeStampedModel(models.Model):
    """Abstract model with immutable creation and mutable update timestamps."""

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True

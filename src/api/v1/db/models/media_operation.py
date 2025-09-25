from mongodesu import Model 
from mongodesu.fields import StringField, BooleanField, NumberField, ForeignField, DateField

from src.api.v1.db.models.medias import Media
from datetime import datetime, timezone

class MediaOperation(Model):
    collection_name = "media_operations"
    media_id = ForeignField(Media, required=True)
    operation_type = StringField(required=True)
    status = StringField(required=True)
    progress = NumberField(default=0)
    error_message = StringField(required=False, default=None)
    started_at = DateField(required=True, default=lambda: datetime.now(timezone.utc))
    completed_at = DateField(required=False, default=None)
    is_active = BooleanField(default=True)
    
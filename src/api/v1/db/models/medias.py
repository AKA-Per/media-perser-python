from mongodesu import Model
from mongodesu.fields import StringField, NumberField
 
class Media(Model):
    collection_name = "medias"
    file_name = StringField(required=True)
    file_path = StringField(required=True)
    file_size = NumberField(required=True)  # Size in bytes
    
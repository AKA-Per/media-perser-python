from src.api.v1.db.models.medias import Media
from src.api.v1.db.models.media_operation import MediaOperation
from mongodesu.fields import ObjectId

def get_all_medias() -> list:
    medias = Media.find({})
    results = []
    print(medias)
    for media in medias:
        ops = MediaOperation.find({"media_id": str(media._id)})
        results.append({
            "media": media.to_dict(),
            "operations": [op.to_dict() for op in ops]
        })
        
    print(results)
    return results


def get_media_with_operations(media_id: str) -> dict:
    media = Media.find_one({"_id": ObjectId(media_id)})
    print(media)
    if not media:
        return None
    ops = MediaOperation.find({"media_id": media_id})
    print(ops)
    return {
        "media": media.to_dict(),
        "operations": [op.to_dict() for op in ops]
    }
    
def get_media_by_id(media_id: str) -> Media:
    return Media.find_one({"_id": ObjectId(media_id)})
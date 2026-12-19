from app.core.exceptions import AccesRefuse, ConflitMetier, Introuvable
from app.models import Item
from app.repositories.item import ItemRepository


class ItemService:
    def __init__(self, items: ItemRepository):
        self.items = items

    def get(self, item_id, *, lock=False):
        item = self.items.get(item_id, lock=lock)
        if item is None:
            raise Introuvable(f"Item {item_id} introuvable")
        return item

    def detail(self, item_id):
        return self.get(item_id), self.items.reputation(item_id)

    def list(self, **filters):
        return self.items.list(**filters)

    @staticmethod
    def check_owner(item, current_user_id):
        if item.owner_id != current_user_id:
            raise AccesRefuse("Vous n'êtes pas le propriétaire de ce matériel.")

    def create(self, payload, *, current_user_id):
        return self.items.add(Item(**payload.model_dump(), owner_id=current_user_id))

    def update(self, item_id, payload, *, current_user_id, partial=True):
        item = self.get(item_id, lock=True)
        self.check_owner(item, current_user_id)
        for name, value in payload.model_dump(exclude_unset=partial).items():
            setattr(item, name, value)
        return self.items.save(item)

    def delete(self, item_id, *, current_user_id):
        item = self.get(item_id, lock=True)
        self.check_owner(item, current_user_id)
        if self.items.has_reservations(item_id):
            raise ConflitMetier(
                "Cette annonce a des réservations. Rendez-la indisponible pour conserver son historique."
            )
        self.items.delete(item)

from app.core.exceptions import Introuvable
from app.models import Item
from app.repositories.item import ItemRepository
from app.repositories.user import UserRepository


class ItemService:
    def __init__(self, items: ItemRepository, users: UserRepository):
        self.items, self.users = items, users

    def get(self, item_id, *, lock=False):
        item = self.items.get(item_id, lock=lock)
        if item is None:
            raise Introuvable(f"Item {item_id} introuvable")
        return item

    def list(self, **filters):
        return self.items.list(**filters)

    def check_owner(self, owner_id):
        if self.users.get(owner_id) is None:
            raise Introuvable(f"Propriétaire {owner_id} introuvable")

    def create(self, payload):
        self.check_owner(payload.owner_id)
        return self.items.add(Item(**payload.model_dump()))

    def update(self, item_id, payload, *, partial=True):
        item = self.get(item_id, lock=True)
        values = payload.model_dump(exclude_unset=partial)
        if "owner_id" in values:
            self.check_owner(values["owner_id"])
        for name, value in values.items():
            setattr(item, name, value)
        return self.items.save(item)

    def delete(self, item_id):
        self.items.delete(self.get(item_id, lock=True))

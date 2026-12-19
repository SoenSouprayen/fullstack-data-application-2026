from app.core.exceptions import EmailDejaUtilise
from app.core.security import hash_password, verify_password
from app.models import User
from app.repositories.user import UserRepository

# Le même coût de vérification est payé si l'email n'existe pas.
DUMMY_HASH = hash_password("mot-de-passe-factice-sans-compte")


class AuthService:
    def __init__(self, users: UserRepository):
        self.users = users

    def register(self, payload):
        if self.users.get_by_email(str(payload.email)) is not None:
            raise EmailDejaUtilise("Cet email est déjà utilisé.")
        return self.users.add(
            User(
                email=str(payload.email),
                display_name=payload.display_name,
                password_hash=hash_password(payload.password),
            )
        )

    def authenticate(self, email: str, password: str):
        user = self.users.get_by_email(email)
        valid = verify_password(password, user.password_hash if user else DUMMY_HASH)
        return user if user is not None and valid else None

    def update_profile(self, user: User, payload):
        user.display_name = payload.display_name
        return self.users.save(user)

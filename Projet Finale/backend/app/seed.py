from sqlalchemy import select

from app.db.session import SessionLocal
from app.models import User


def main():
    # Démonstration uniquement : aucune authentification avant la séance 5.
    with SessionLocal.begin() as db:
        for email, name in [("demo@esiee.fr", "Démo"), ("emprunteur@esiee.fr", "Emprunteur démo")]:
            if db.scalar(select(User).where(User.email == email)) is None:
                db.add(User(email=email, display_name=name, password_hash="hash_factice"))


if __name__ == "__main__":
    main()

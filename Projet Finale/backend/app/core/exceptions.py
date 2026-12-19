class ErreurMetier(Exception):
    """Une erreur lisible, indépendante de FastAPI et des codes HTTP."""


class Introuvable(ErreurMetier):
    pass


class ConflitMetier(ErreurMetier):
    pass


class AccesRefuse(ErreurMetier):
    pass


class EmailDejaUtilise(ConflitMetier):
    pass

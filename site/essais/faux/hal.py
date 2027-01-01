"""Faux module hal : pins lues dans le scenario en cours (cf. simulateur.py)."""
import scenario


class component:
    def __init__(self, nom):
        pass

    def ready(self):
        pass

    def exit(self):
        pass


def get_value(nom):
    pins = scenario.lire()["pins"]
    if nom not in pins:
        raise RuntimeError("Can't set value: pin / param %s not found" % nom)
    return pins[nom]

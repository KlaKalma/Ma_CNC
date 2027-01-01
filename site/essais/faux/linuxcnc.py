"""Faux module linuxcnc 2.9 : seulement ce que lecteur.py a le droit d'utiliser.
Ni command ni error_channel : s'en servir ferait echouer les essais."""
import scenario

MODE_MANUAL, MODE_AUTO, MODE_MDI = 1, 2, 3
STATE_ESTOP, STATE_ESTOP_RESET, STATE_OFF, STATE_ON = 1, 2, 3, 4
INTERP_IDLE, INTERP_READING, INTERP_PAUSED, INTERP_WAITING = 1, 2, 3, 4


class error(Exception):
    pass


class stat:
    def poll(self):
        s = scenario.lire()["stat"]
        if s is None:
            raise error("emcStatusBuffer invalid err=3")
        self.__dict__.update(s)

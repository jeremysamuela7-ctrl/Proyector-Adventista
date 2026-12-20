from dataclasses import dataclass


@dataclass
class Sesion:
    publicado: str = ""
    negro: bool = True

    @property
    def visible(self):
        return "" if self.negro else self.publicado

    def proyectar(self, texto):
        if texto.strip():
            self.publicado = texto.strip()
            self.negro = False

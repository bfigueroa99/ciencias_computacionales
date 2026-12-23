class Cuenta:
    """Una cuenta con titular y saldo, en pesos."""

    def __init__(self, titular, saldo=0):  # corre al crear el objeto
        self.titular = titular
        self.saldo = saldo

    def disponible(self):
        return self.saldo

    def depositar(self, monto):
        if monto <= 0:
            raise ValueError("el monto tiene que ser positivo")
        self.saldo += monto

    def girar(self, monto):
        if monto <= 0:
            raise ValueError("el monto tiene que ser positivo")
        if monto > self.disponible():
            raise ValueError("no alcanza")
        self.saldo -= monto

    def __repr__(self):  # cómo se muestra el objeto
        return f"Cuenta({self.titular!r}, {self.saldo})"

    def __eq__(self, otra):  # qué significa ==
        if not isinstance(otra, Cuenta):
            return NotImplemented
        return (self.titular, self.saldo) == (otra.titular, otra.saldo)


class CuentaConCredito(Cuenta):
    """Hereda de Cuenta y solo cambia cuánto se puede girar."""

    def __init__(self, titular, saldo=0, credito=0):
        super().__init__(titular, saldo)  # lo que ya hace Cuenta
        self.credito = credito

    def disponible(self):
        return self.saldo + self.credito

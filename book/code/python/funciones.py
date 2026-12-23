def saludar(nombre, saludo="Hola", *, signo="."):
    """saludo y signo tienen valor por omisión; signo va solo por nombre."""
    return f"{saludo}, {nombre}{signo}"


def anotar_mal(tarea, lista=[]):  # la trampa: la misma lista en cada llamada
    lista.append(tarea)
    return lista


def anotar(tarea, lista=None):
    """La forma correcta: None quiere decir «no me la dieron»."""
    if lista is None:
        lista = []  # una lista nueva en cada llamada
    lista.append(tarea)
    return lista


def promedio(*numeros):
    """Acepta cualquier cantidad: numeros llega como una tupla."""
    if not numeros:
        raise ValueError("promedio de nada")
    return sum(numeros) / len(numeros)


def contador():
    """Devuelve una función que recuerda cuántas veces la llamaron."""
    cuenta = 0

    def siguiente():
        nonlocal cuenta  # sin esto, cuenta sería otra variable, local
        cuenta += 1
        return cuenta

    return siguiente


def aplicar(funcion, valores):
    """Una función es un valor: se recibe y se llama como cualquier otra."""
    return [funcion(x) for x in valores]

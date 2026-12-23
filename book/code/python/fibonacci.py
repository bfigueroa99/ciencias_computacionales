def fibonacci(n, llamadas):
    """Recursivo y directo: rehace las mismas cuentas una y otra vez."""
    llamadas.append(n)
    if n < 2:
        return n
    return fibonacci(n - 1, llamadas) + fibonacci(n - 2, llamadas)


def fibonacci_memo(n, llamadas, memo=None):
    """Lo mismo, pero anota cada resultado y no lo vuelve a calcular."""
    llamadas.append(n)
    if memo is None:
        memo = {}
    if n < 2:
        return n
    if n not in memo:
        memo[n] = (fibonacci_memo(n - 1, llamadas, memo)
                   + fibonacci_memo(n - 2, llamadas, memo))
    return memo[n]

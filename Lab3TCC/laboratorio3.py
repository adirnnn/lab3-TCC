from dataclasses import dataclass, field
import os
from PIL import Image, ImageDraw, ImageFont


@dataclass
class nodo:
    valor: str
    izquierdo: object = None
    derecho: object = None
    id: int = field(default=0)


contador = 0


def crear_nodo(valor, izquierdo=None, derecho=None):
    global contador
    contador += 1
    return nodo(valor, izquierdo, derecho, contador)


def copiar_arbol(raiz):
    if raiz is None:
        return None

    return crear_nodo(
        raiz.valor,
        copiar_arbol(raiz.izquierdo),
        copiar_arbol(raiz.derecho),
    )


def es_simbolo(token):
    return token not in {"|", ".", "*", "+", "?", "(", ")"}


def necesita_concatenacion(anterior, actual):
    termina = es_simbolo(anterior) or anterior in {")", "*", "+", "?"}
    inicia = es_simbolo(actual) or actual == "("
    return termina and inicia


def agregar_concatenacion(expresion):
    tokens = [token for token in expresion if not token.isspace()]
    resultado = []

    for indice, token in enumerate(tokens):
        resultado.append(token)

        if indice + 1 < len(tokens):
            if necesita_concatenacion(token, tokens[indice + 1]):
                resultado.append(".")

    return resultado


def prioridad(operador):
    prioridades = {
        "|": 1,
        ".": 2,
        "*": 3,
        "+": 3,
        "?": 3,
    }
    return prioridades.get(operador, 0)


def infix_a_postfix(expresion):
    tokens = agregar_concatenacion(expresion)
    salida = []
    pila = []

    for token in tokens:
        if es_simbolo(token):
            salida.append(token)
        elif token == "(":
            pila.append(token)
        elif token == ")":
            while pila and pila[-1] != "(":
                salida.append(pila.pop())

            if not pila:
                raise ValueError("parentesis sin cerrar")

            pila.pop()
        else:
            while (
                pila
                and pila[-1] != "("
                and prioridad(pila[-1]) >= prioridad(token)
            ):
                salida.append(pila.pop())

            pila.append(token)

    while pila:
        if pila[-1] == "(":
            raise ValueError("parentesis sin cerrar")

        salida.append(pila.pop())

    return salida


def postfix_a_arbol(postfix):
    pila = []

    for token in postfix:
        if es_simbolo(token):
            pila.append(crear_nodo(token))
        elif token == "*":
            if not pila:
                raise ValueError("expresion postfix invalida")

            operando = pila.pop()
            pila.append(crear_nodo("*", operando))
        elif token == "+":
            if not pila:
                raise ValueError("expresion postfix invalida")

            operando = pila.pop()
            copia = copiar_arbol(operando)
            estrella = crear_nodo("*", copia)
            pila.append(crear_nodo(".", operando, estrella))
        elif token == "?":
            if not pila:
                raise ValueError("expresion postfix invalida")

            operando = pila.pop()
            epsilon = crear_nodo("epsilon")
            pila.append(crear_nodo("|", operando, epsilon))
        elif token in {"|", "."}:
            if len(pila) < 2:
                raise ValueError("expresion postfix invalida")

            derecho = pila.pop()
            izquierdo = pila.pop()
            pila.append(crear_nodo(token, izquierdo, derecho))

    if len(pila) != 1:
        raise ValueError("expresion postfix invalida")

    return pila[0]


def contar_hojas(actual):
    if actual is None:
        return 0

    if actual.izquierdo is None and actual.derecho is None:
        return 1

    return contar_hojas(actual.izquierdo) + contar_hojas(actual.derecho)


def altura(actual):
    if actual is None:
        return 0

    return 1 + max(altura(actual.izquierdo), altura(actual.derecho))


def asignar_posiciones(actual, nivel, siguiente_hoja, posiciones):
    if actual.izquierdo is None and actual.derecho is None:
        posicion_x = siguiente_hoja[0]
        siguiente_hoja[0] += 1
    else:
        posiciones_hijos = []

        if actual.izquierdo:
            posiciones_hijos.append(
                asignar_posiciones(actual.izquierdo, nivel + 1, siguiente_hoja, posiciones)
            )

        if actual.derecho:
            posiciones_hijos.append(
                asignar_posiciones(actual.derecho, nivel + 1, siguiente_hoja, posiciones)
            )

        posicion_x = sum(posiciones_hijos) / len(posiciones_hijos)

    posiciones[actual.id] = (posicion_x, nivel)
    return posicion_x


def dibujar_nodos(dibujo, actual, posiciones, separacion_x, separacion_y, fuente):
    x, y = posiciones[actual.id]
    x = 70 + x * separacion_x
    y = 60 + y * separacion_y

    for hijo in (actual.izquierdo, actual.derecho):
        if hijo:
            hijo_x, hijo_y = posiciones[hijo.id]
            hijo_x = 70 + hijo_x * separacion_x
            hijo_y = 60 + hijo_y * separacion_y
            dibujo.line((x, y + 25, hijo_x, hijo_y - 25), fill="black", width=2)
            dibujar_nodos(dibujo, hijo, posiciones, separacion_x, separacion_y, fuente)

    texto = actual.valor
    caja = dibujo.textbbox((0, 0), texto, font=fuente)
    ancho = max(56, caja[2] - caja[0] + 20)
    dibujo.rounded_rectangle(
        (x - ancho / 2, y - 25, x + ancho / 2, y + 25),
        radius=10,
        fill="#dbeafe",
        outline="#1e3a8a",
        width=2,
    )
    dibujo.text((x - (caja[2] - caja[0]) / 2, y - 7), texto, fill="black", font=fuente)


def dibujar_arbol(raiz, nombre):
    hojas = contar_hojas(raiz)
    niveles = altura(raiz)
    separacion_x = 120
    separacion_y = 110
    ancho = max(900, 140 + (hojas - 1) * separacion_x)
    alto = max(500, 120 + (niveles - 1) * separacion_y)
    imagen = Image.new("RGB", (ancho, alto), "white")
    dibujo = ImageDraw.Draw(imagen)
    fuente = ImageFont.load_default()
    posiciones = {}

    asignar_posiciones(raiz, 0, [0], posiciones)
    dibujar_nodos(dibujo, raiz, posiciones, separacion_x, separacion_y, fuente)

    os.makedirs("salida", exist_ok=True)
    ruta = os.path.join("salida", f"{nombre}.png")
    imagen.save(ruta)
    return ruta


def procesar_archivo(nombre_archivo):
    with open(nombre_archivo, "r", encoding="utf-8") as archivo:
        expresiones = [linea.strip() for linea in archivo if linea.strip()]

    for indice, expresion in enumerate(expresiones, start=1):
        postfix = infix_a_postfix(expresion)
        raiz = postfix_a_arbol(postfix)
        imagen = dibujar_arbol(raiz, f"arbol_{indice}")

        print(f"expresion {indice}: {expresion}")
        print(f"postfix: {''.join(postfix)}")
        print(f"arbol creado: {imagen}")
        print()


if __name__ == "__main__":
    procesar_archivo("expresiones.txt")

# laboratorio 3 - teoria de la computacion

este repositorio contiene la solucion del laboratorio 3 del curso teoria de la computacion.

## Link a Video
https://youtu.be/a1KVnABSzUU

## contenido

- `laboratorio3.py`: programa que convierte expresiones regulares de infix a postfix y construye su arbol sintactico.
- `expresiones.txt`: archivo de entrada con las cuatro expresiones solicitadas.
- `salida/`: imagenes png de los arboles sintacticos generados.
- `documentacion/`: archivos pdf con la entrega del laboratorio.

## funcionamiento

el programa procesa cada linea de `expresiones.txt`. primero agrega de forma interna el operador de concatenacion cuando es necesario, despues aplica shunting yard para convertir la expresion de infix a postfix. finalmente construye y dibuja el arbol sintactico.

las extensiones se simplifican de esta forma:

- `r+` se convierte en `r.r*`.
- `r?` se convierte en `(r|epsilon)`.

## ejecucion

se necesita python y la libreria pillow.

```powershell
cd Lab3TCC
python laboratorio3.py
```

al ejecutar el programa se muestra en consola la expresion original, su forma postfix y la ruta de la imagen creada. las imagenes se guardan en la carpeta `salida`.

## expresiones procesadas

```txt
(a*|b*)+
((epsilon|a)|b*)*
(a|b)*abb(a|b)*
0?(1?)?0*
```

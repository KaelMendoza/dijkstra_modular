# Introducción del proyecto

Calculadora de nodos es un programa web que calcula la ruta más corta entre dos puntos de una red y la
dibuja sobre un mapa de México. Es la versión final y corregida, con un cambio completo en diseño de la página web.

## En qué consiste

El programa permite ver la red completa sobre el mapa de Méxiico y el costo, elegir las rutas ya predestinadas,
seleccionar los nodos independientemente, agregar nodos y conexiones con su propio costo y revisar en forma de 
tabla las conexiones ya guardadas. 


## Cómo funciona

Antes los datos se guardaban en un archivo csv. Ahora se guardan en una base de
datos SQLite .db con dos tablas relacionadas:

- `nodos`: cada nodo con su nombre y su ubicación (latitud y longitud).
- `conexiones`: cada tramo, que apunta a dos nodos y guarda su distancia.

Así el nombre de un nodo se escribe una sola vez y las conexiones solo lo
referencian. La base impide datos malos: nombres repetidos, distancias de 0 o
negativas y conexiones hacia nodos que no existen.

Al abrir la página, el programa lee la base **una sola vez** y arma la red en
memoria. Cada vez que se guarda algo nuevo, se actualiza la base y también la
memoria, para que lo que se ve en pantalla siempre coincida con lo guardado.

## Herramientas usadas

- Python 3.12
- Streamlit, pandas y Plotly 
- SQLite, que ya viene incluido en Python
- DBeaver, para revisar las tablas, las llaves foráneas y los registros
- flake8, para revisar las buenas prácticas de programación
- Git y GitHub, para el control de versiones

## Cómo ejecutarlo

```
pip install -r requirements.txt
streamlit run app.py
```


## Conclusión del curso


> - ¿Qué aprendí en Programación III a lo largo del semestre?
    Aprendimos recursividad, ciclos, un rápido repaso de Git y de SQL y manejo 
    de streamlit.

> - ¿Qué temas o dinámicas me gustaron más y por qué?
    En general todas me gustaron todas, la forma de enseñar del docente siempre
    fue muy buena, ademas de asumir el trabajo de reforzar los conocimientos que 
    no se adquirieron de la mejor forma en los semesttres anteriores y ayudarnos
    a repasar.

> - ¿Qué no me gustó o se me hizo difícil?
    La lógica de programación es lo que siempre se me dificulta.

> - ¿Qué áreas de la materia o del curso podrían mejorar?
    Yo realmente me senti cómodo, no tengo ninguna recomendación.

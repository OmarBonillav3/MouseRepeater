# MouseRepeater

Herramienta para grabar movimientos y clicks del mouse y reproducirlos infinitamente. Todo corre desde la terminal, sin instaladores ni interfaces gráficas.

---

## Estructura del proyecto

```
MouseRepeater/
├── MouseRepeater.py   ← script principal
├── records/          ← aquí se guardan las grabaciones (archivos .json)
└── README.md
```

---

## Requisitos

- **Python 3.8 o superior**
  Verifica que lo tengas instalado abriendo una terminal y ejecutando:
  ```
  python --version
  ```
  Si no lo tienes, descárgalo desde https://www.python.org/downloads/

- **Windows** (el script usa `cls` y captura eventos del teclado nativos de Windows)

---

## Instalación de dependencias

Abre una terminal en la carpeta `MouseRepeater` y ejecuta:

```
python -m pip install pyautogui keyboard pynput
```

Solo hace falta hacerlo una vez.

| Librería     | Para qué se usa                                      |
|--------------|------------------------------------------------------|
| `pyautogui`  | Reproducir los movimientos y clicks del mouse        |
| `keyboard`   | Detectar las teclas F8 y ESC durante grabación/replay|
| `pynput`     | Capturar los eventos del mouse durante la grabación  |

---

## Cómo ejecutarlo

Abre una terminal, navega hasta la carpeta del proyecto y ejecuta:

```
python MouseRepeater.py
```

---

## Menú principal

Al iniciar verás este menú navegable:

```
==================================================
   MouseRepeater
==================================================
  Flechas = navegar  |  Enter = seleccionar  |  ESC = salir

 >  Grabar sin guardar
    Grabar y guardar
    Abrir records
    Salir
```

Usa las **flechas ↑ ↓** para moverte y **Enter** para seleccionar.

---

## Opciones

### 1. Grabar sin guardar

Graba tus movimientos y clicks directamente en la memoria RAM. Al cerrar el script los datos desaparecen, sin dejar ningún archivo en el disco.

**Flujo:**
1. Selecciona la opción → cuenta regresiva de 5 segundos
2. Realiza los movimientos y clicks que quieres repetir
3. Pulsa **F8** para detener la grabación → comienza la reproducción infinita automáticamente
4. **F8** pausa la reproducción / **F8** de nuevo la reanuda
5. **ESC** detiene todo y vuelve al menú principal

---

### 2. Grabar y guardar

Igual que la opción anterior, pero guarda la grabación en un archivo `.json` dentro de la carpeta `records/` para poder reutilizarla en el futuro.

**Flujo:**
1. Selecciona la opción → te pedirá un nombre para el archivo
2. Escribe el nombre (sin extensión) y pulsa **Enter**
   - Si el nombre ya existe, te preguntará si deseas sobreescribirlo
3. Cuenta regresiva de 5 segundos
4. Realiza los movimientos y clicks
5. Pulsa **F8** para detener la grabación → el archivo se guarda y comienza la reproducción
6. **F8** pausa / reanuda · **ESC** vuelve al menú

> Los archivos se guardan como `records/nombre.json` e incluyen el nombre, la fecha de grabación y todos los eventos.

---

### 3. Abrir records

Lista todas las grabaciones guardadas y permite ejecutar cualquiera de ellas.

**Flujo:**
1. Selecciona la opción → aparece la lista de grabaciones disponibles
2. Usa las **flechas ↑ ↓** para navegar y **Enter** para ejecutar
3. Verás los detalles del record (número de eventos y fecha de grabación)
4. Cuenta regresiva de 5 segundos → comienza la reproducción infinita
5. **F8** pausa / reanuda · **ESC** vuelve al menú

> Si la carpeta `records/` está vacía, el script lo indica y vuelve al menú automáticamente.

---

## Teclas de control

| Tecla                          | Acción                                              |
|--------------------------------|-----------------------------------------------------|
| **F8** (durante grabación)     | Detener la grabación e iniciar reproducción         |
| **F8** (durante reproducción)  | Pausar                                              |
| **F8** (en pausa)              | Reanudar                                            |
| **ESC**                        | Cancelar grabación / detener reproducción / salir   |
| **Mouse a esquina sup-izq**    | Parada de emergencia (FailSafe de pyautogui)        |

---

## Parada de emergencia

`pyautogui` tiene un mecanismo de seguridad llamado **FailSafe**: si mueves el mouse rápidamente hacia la **esquina superior izquierda** de la pantalla mientras el script está reproduciendo, se detiene inmediatamente. Útil si la reproducción hace algo inesperado y no puedes pulsar ESC.

---

## Gestión de grabaciones

Las grabaciones son archivos `.json` simples en la carpeta `records/`. Puedes:

- **Borrarlas** manualmente desde el explorador de archivos
- **Copiarlas** o **moverlas** a otro equipo (mismo script, misma resolución de pantalla recomendada)
- **Abrirlas** con cualquier editor de texto para inspeccionar los eventos

> Las coordenadas del mouse son absolutas en píxeles. Si cambias la resolución o la escala de pantalla entre grabación y reproducción, los movimientos pueden quedar desplazados.

---

## Reiniciar una grabación

No hay opción de "borrar y regrabar" dentro del script intencionalmente. Para grabar algo nuevo basta con:

- **Opción 1 o 2** → cada ejecución empieza desde cero
- Para reemplazar un record guardado → elige opción 2, escribe el mismo nombre y confirma sobreescritura

---

## Ejemplo de uso rápido

```
1. python MouseRepeater.py
2. Selecciona "Grabar sin guardar"
3. Espera la cuenta de 5 segundos
4. Haz los movimientos y clicks que quieres automatizar
5. Pulsa F8
6. El script los repite infinitamente
7. Pulsa ESC cuando termines
```

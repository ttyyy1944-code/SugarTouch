# SugarTouch

Panel flotante ligero de controles táctiles para Minecraft Java en escritorios Linux Android con X11 (por ejemplo, Termux:X11 + Debian PRoot).

## Funciones del prototipo

- Ventana flotante, sin bordes, siempre encima y arrastrable.
- Controles de mantener-pulsado: WASD, SPACE, SHIFT, CTRL, E, Q, F y teclas 1–5.
- Botón **SOLTAR TODO** para liberar cualquier tecla retenida.
- Usa eventos XTest de `xdotool`, no requiere `/dev/uinput`, root ni Shizuku.

## Requisitos

Debian/Ubuntu:
```sh
sudo apt install python3-tk xdotool
```

## Ejecutar

```sh
python3 sugartouch.py
```

## Foco y ratón: limitación importante

Abre Minecraft y deja su ventana enfocada antes de tocar SugarTouch. El panel usa una ventana X11 override-redirect y widgets que no solicitan foco; los eventos de teclado XTest se envían a la ventana que conserva el foco. No se fuerza el foco del juego al tocar cada botón.

La compatibilidad depende del gestor de ventanas, compositor, servidor X11 y versión de LWJGL. Al tocar el panel, el puntero del ratón pasa físicamente por encima del panel: algunos juegos pueden liberar la captura del ratón, por lo que no se garantiza que puedas mover la cámara simultáneamente mientras pulsas el panel con el mismo puntero táctil. Para apuntar, prueba a usar una zona de pantalla libre o vuelve a hacer clic en el juego si pierde la captura.

Prueba primero en un mundo seguro. Si una tecla queda retenida, toca **SOLTAR TODO** o cierra el panel.

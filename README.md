# Ulauncher Clipboard History

Historial del portapapeles para Ulauncher 6 en X11, sobre CopyQ: texto, URLs, comandos, imágenes con miniatura y archivos.

Requiere CopyQ: `sudo apt install copyq`

| Escribe | Resultado |
|---|---|
| `c` | Lo más reciente |
| `c algo` | Busca |
| `c img`, `c url`, `c cmd`, `c txt`, `c file` | Filtra por tipo |
| `c borrar` | Vacía el historial |

## Privacidad

No se guarda lo que copian las apps excluidas (1Password y Proton Pass por defecto), ni lo marcado con `x-kde-passwordManagerHint`. Las extensiones de navegador de esos gestores copian como el navegador, así que pueden no detectarse. El historial no está cifrado y se borra a las 24 horas.

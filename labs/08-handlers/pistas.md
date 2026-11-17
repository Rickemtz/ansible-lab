En la plantilla cambia `80` por `{{ nginx_puerto }}` en las dos líneas `listen`.
---
`handlers:` va al mismo nivel que `tasks:` (dentro del play), y el texto de `notify:` debe coincidir **exactamente** con el `name:` del handler.
---
Ojo con el orden: si la task del servicio con `state: started` va al final y el handler reinicia nginx, todo queda bien. El handler se ejecuta después de todas las tasks.

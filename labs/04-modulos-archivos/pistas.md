Necesitas cinco tasks, cada una con un módulo: `file`, `copy`, `file` (con `state: link`), `lineinfile`, `file` (con `state: absent`).
---
No olvides `become: true`: todos esos archivos pertenecen a root.
---
Para reemplazar la línea de `/etc/environment` usa `regexp: '^APP_ENV='` junto con `line:`. Sin `regexp` se añadiría una línea nueva y quedarían dos.

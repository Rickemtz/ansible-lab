# Lab 08 · Handlers: reiniciar solo cuando hace falta

Si cambias la configuración de nginx, hay que reiniciarlo. Pero si **no** cambió, reiniciarlo
sería una interrupción innecesaria. Para eso existen los **handlers**: tasks que solo se ejecutan
cuando otra task los **notifica** y esa task produjo un cambio (`changed`).

```
  tasks:
    - name: Configuración de nginx
      ansible.builtin.template:
        src: templates/sitio.conf.j2
        dest: /etc/nginx/sites-available/default
      notify: Reiniciar nginx            # ← solo si hubo cambio

  handlers:
    - name: Reiniciar nginx              # ← mismo nombre exacto
      ansible.builtin.service:
        name: nginx
        state: restarted
```

Detalles importantes:

- Los handlers se ejecutan **al final del play**, una sola vez, aunque los notifiquen varias tasks.
- Si una task falla antes del final, los handlers pendientes no corren (salvo `--force-handlers`).
- `ansible.builtin.meta: flush_handlers` los fuerza a ejecutarse en ese punto.

## Tareas

En tu carpeta tienes `templates/sitio.conf.j2` (configuración de nginx con el puerto **fijo en 80**).

1. Crea `group_vars/web.yml` con `nginx_puerto: 8080`.
2. Modifica `templates/sitio.conf.j2` para que el puerto salga de la variable `nginx_puerto`.
3. Crea `templates/index.html.j2` cuyo contenido sea: `<h1>Hola desde {{ inventory_hostname }}</h1>`
4. Crea `nginx.yml` para el grupo **web** que:
   - Instale nginx.
   - Copie la plantilla del sitio a `/etc/nginx/sites-available/default` y **notifique** un handler que reinicie nginx.
   - Copie la plantilla del index a `/var/www/html/index.html`.
   - Asegure nginx iniciado y habilitado.
   - Defina el handler `Reiniciar nginx`.

El verificador va a "estropear" la configuración de nginx a propósito y volverá a ejecutar tu
playbook: comprobará que el handler se dispare y deje todo bien.

> Prueba: `lab ssh node1` → `curl localhost:8080`

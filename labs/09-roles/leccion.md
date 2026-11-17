# Lab 09 · Roles: organiza tu código como un profesional

Cuando los playbooks crecen se vuelven inmanejables. Los **roles** empaquetan tasks, handlers,
plantillas, archivos y variables en una estructura estándar y reutilizable.

## Estructura de un rol

```
roles/
  webserver/
    tasks/main.yml        # las tasks (sin "hosts", solo la lista)
    handlers/main.yml     # los handlers
    templates/            # plantillas .j2 (se encuentran sin poner la ruta)
    files/                # archivos para copy
    defaults/main.yml     # variables por defecto (prioridad MÍNIMA, fáciles de sobrescribir)
    vars/main.yml         # variables internas (prioridad alta)
    meta/main.yml         # metadatos y dependencias
```

Genera el esqueleto con:

```
ansible-galaxy init roles/webserver
```

Y úsalo en un playbook:

```
- name: Servidores web
  hosts: web
  become: true
  roles:
    - role: webserver
      vars:
        nginx_puerto: 8081
```

> Dentro de un rol, `template: src: index.html.j2` busca automáticamente en `roles/<rol>/templates/`.

## Tareas

1. Crea el rol `comun` que, en **todos** los nodos:
   - Instale los paquetes de la lista `paquetes_comunes` (definida en `defaults/main.yml` con `tree` y `wget`).
     Usa `ansible.builtin.package`, que elige apt o dnf automáticamente.
   - Cree `/etc/gestionado_por` con el contenido `ansible`.
2. Crea el rol `webserver` que instale y configure nginx (lo que hiciste en el lab 08):
   - `defaults/main.yml` con `nginx_puerto: 80`
   - plantillas `sitio.conf.j2` e `index.html.j2` (con `Hola desde {{ inventory_hostname }}`) en `templates/`
   - el handler `Reiniciar nginx` en `handlers/main.yml`
3. Crea `site.yml` con dos plays:
   - `hosts: all` → rol `comun`
   - `hosts: web` → rol `webserver` con `nginx_puerto: 8081`

Los servidores son nuevos: tu playbook debe hacer todo desde cero.

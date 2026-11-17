# Lab 04 · Archivos, directorios y configuración

La mayor parte de la administración de sistemas es manipular archivos. Estos son los módulos que
usarás todos los días:

## Módulos clave

- `ansible.builtin.file`: crea/borra directorios, archivos vacíos, enlaces; cambia permisos y dueños.
- `ansible.builtin.copy`: copia un archivo desde tu máquina (`src`) o con contenido en línea (`content`).
- `ansible.builtin.lineinfile`: asegura que **una línea** exista (o no) en un archivo.
- `ansible.builtin.blockinfile`: asegura un **bloque** de varias líneas.

```
- name: Directorio con permisos
  ansible.builtin.file:
    path: /srv/datos
    state: directory        # directory | file | link | absent | touch
    owner: root
    mode: "0750"            # ¡siempre entre comillas!

- name: Enlace simbólico
  ansible.builtin.file:
    src: /srv/datos         # a dónde apunta
    dest: /datos            # el enlace
    state: link

- name: Una línea en un archivo
  ansible.builtin.lineinfile:
    path: /etc/ejemplo.conf
    regexp: '^OPCION='      # si existe una línea así, la reemplaza
    line: 'OPCION=valor'
```

> Con `copy` y `src:` Ansible busca el archivo relativo al playbook (o en una carpeta `files/`).

## Tareas

Crea `archivos.yml` que se aplique a **todos** los nodos (`hosts: all`) y:

1. Cree el directorio `/opt/miapp` con dueño `root` y permisos `0755`.
2. Copie el archivo `config.ini` (ya está en tu carpeta) a `/opt/miapp/config.ini` con permisos `0640`.
3. Cree el enlace simbólico `/etc/miapp.ini` que apunte a `/opt/miapp/config.ini`.
4. Asegure que en `/etc/environment` exista la línea `APP_ENV=produccion`.
   Ojo: en los servidores ya hay una línea `APP_ENV=desarrollo` que debes **reemplazar**, no duplicar.
5. Elimine el archivo `/tmp/basura.log` que alguien dejó en los servidores.

Ejecútalo dos veces: la segunda debe dar `changed=0`.

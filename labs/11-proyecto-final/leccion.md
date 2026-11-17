# Lab 11 · Proyecto final: infraestructura completa

Hora de juntar todo. Vas a construir desde cero la infraestructura de una tienda en línea con
**un solo comando**: `ansible-playbook site.yml`

Esta vez no hay recetas paso a paso: tienes los requisitos, como en un trabajo real.

## Nuevos conceptos

**Tags**: etiquetan tasks/roles para ejecutar solo una parte.

```
roles:
  - role: webserver
    tags: web

ansible-playbook site.yml --tags web        # solo lo etiquetado "web"
ansible-playbook site.yml --skip-tags db
ansible-playbook site.yml --list-tags
```

**changed_when / failed_when**: tú decides cuándo una task cuenta como "changed" o "failed".
Imprescindible con `command`/`shell`, que siempre dicen "changed":

```
- name: Crear algo con un comando
  ansible.builtin.command: mi-herramienta crear foo
  register: r
  changed_when: "'creado' in r.stdout"
```

## Requisitos

### Rol `comun` (todos los nodos, tag `comun`)
- Crea los usuarios de la lista `admins` (`ana` y `luis`), con shell `/bin/bash`.
- Instala `tree`.
- Genera `/etc/motd` desde una plantilla que incluya al menos el texto `Servidor: <inventory_hostname>`.

### Rol `webserver` (grupo web, tag `web`)
- nginx en el puerto **80**, iniciado y habilitado.
- `index.html` con el texto `Tienda en <inventory_hostname>`.
- Handler para reiniciar nginx cuando cambie su configuración.

### Rol `basedatos` (grupo db, tag `db`)
- Instala `mariadb-server`, servicio `mariadb` iniciado y habilitado.
- Crea la base de datos `tienda`.
  Pista: `mysql -e "CREATE DATABASE IF NOT EXISTS tienda"` funciona como root sin contraseña,
  pero haz que la task **solo reporte changed cuando de verdad la creó**.

### Generales
- `site.yml` aplica los tres roles con sus tags.
- **Todo idempotente**: la segunda ejecución debe dar `changed=0` en todos los hosts.
- Las variables (`admins`, etc.) van en `defaults/` o `group_vars/`, no escritas en las tasks.

> En el mundo real usarías la colección `community.mysql` para gestionar bases de datos.
> Aquí lo hacemos con `command` para que practiques `register` + `changed_when`.

¡Mucho éxito! 🚀

# Lab 02 · Comandos ad-hoc

Antes de escribir playbooks conviene dominar los **comandos ad-hoc**: tareas de una sola línea
para hacer algo rápido en muchos servidores a la vez.

## Anatomía de un comando ad-hoc

```
ansible <patrón> -m <módulo> -a "<argumentos>" [-b]
```

- `<patrón>`: a quién (`all`, `web`, `node3`, `web:db`, `all:!db`…)
- `-m`: el módulo (`ping`, `command`, `copy`, `apt`, `user`, `setup`…)
- `-a`: argumentos del módulo en formato `clave=valor`
- `-b` (**become**): ejecutar como root con sudo. Necesario para instalar paquetes, crear usuarios…

Ejemplos:

```
ansible all -m command -a "uptime"
ansible web -m copy -a "content='hola' dest=/tmp/x.txt"
ansible db -b -m dnf -a "name=git state=present"
ansible node1 -m setup -a "filter=ansible_memtotal_mb"
```

> `command` ejecuta un comando pero **no es idempotente**: siempre reporta "changed".
> Los módulos específicos (`copy`, `apt`, `user`…) sí lo son: si el estado ya es el correcto, no hacen nada.

El inventario ya está creado para ti (`inventory.ini`).

## Tareas (todo con comandos ad-hoc, sin playbooks)

1. Crea en **todos** los nodos el archivo `/tmp/saludo.txt` con el contenido exacto `Hola desde Ansible`
   (módulo `copy` con `content=`).
2. Instala el paquete `tree` en el grupo **web** (módulo `apt`, recuerda `update_cache=yes` y `-b`).
3. Crea el usuario `deploy` en **todos** los nodos (módulo `user`).
4. Usa el módulo `setup` para averiguar qué **distribución** (`ansible_distribution`) tiene `node3`
   y escribe la respuesta (una sola palabra) en el archivo `respuesta.txt` de tu carpeta de trabajo.

## Tip

Ejecuta dos veces el comando del paso 1. La primera vez sale amarillo `CHANGED`, la segunda verde
`SUCCESS`. Eso es **idempotencia**, el superpoder de Ansible.

Documentación de cualquier módulo sin salir de la terminal:

```
ansible-doc copy
ansible-doc -s user     # resumen corto de parámetros
```

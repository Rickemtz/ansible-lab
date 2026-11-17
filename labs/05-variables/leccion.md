# Lab 05 · Variables, group_vars y host_vars

Escribir valores fijos dentro de las tasks hace que tus playbooks no sean reutilizables.
Las **variables** separan el *qué* (datos) del *cómo* (tasks).

## Dónde se definen

Ansible carga variables automáticamente desde carpetas junto al inventario/playbook:

```
group_vars/
  all.yml        # para todos los hosts
  web.yml        # solo para hosts del grupo web
host_vars/
  node3.yml      # solo para node3
```

Y se usan con Jinja2: `{{ nombre_variable }}`

```
# group_vars/all.yml
paquetes:
  - git
  - curl
zona: America/Mexico_City
```

```
- name: Instalar varios paquetes
  ansible.builtin.package:
    name: "{{ item }}"
  loop: "{{ paquetes }}"     # repite la task por cada elemento
```

> Si un valor **empieza** con `{{` debes ponerlo entre comillas: `name: "{{ item }}"`

## Precedencia (de menor a mayor, resumida)

```
defaults de rol < group_vars/all < group_vars/<grupo> < host_vars/<host>
  < vars: del play < -e (extra vars en la línea de comandos)   ← siempre gana
```

## Tareas

1. En `group_vars/all.yml` define la lista `usuarios` con: `ana`, `luis`, `marta`.
2. En `group_vars/web.yml` define `rol_servidor: web`.
3. En `host_vars/node3.yml` define `rol_servidor: base_de_datos`.
4. Crea `usuarios.yml` (para `hosts: all`) que:
   - Cree cada usuario de la lista `usuarios` con shell `/bin/bash` usando `loop`.
     **No escribas los nombres en el playbook**, usa la variable.
   - Escriba el valor de `rol_servidor` en `/etc/rol_servidor` (módulo `copy`, `content`).
   - Tenga en el play `vars:` la variable `mensaje: hola` y escriba `{{ mensaje }}` en `/tmp/mensaje.txt`.
5. Ejecuta el playbook pasando `-e mensaje=aprendiendo-ansible` y observa quién gana.

Explora qué variables ve cada host:

```
ansible-inventory --host node3
ansible all -m debug -a "var=rol_servidor"
```

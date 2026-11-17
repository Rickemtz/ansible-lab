Crea las carpetas: `mkdir -p group_vars host_vars`. Los archivos son YAML normales, por ejemplo:

```
---
rol_servidor: web
```
---
La task de usuarios:

```
    - name: Crear usuarios
      ansible.builtin.user:
        name: "{{ item }}"
        shell: /bin/bash
      loop: "{{ usuarios }}"
```
---
Las `vars:` van al nivel del play (al mismo nivel que `hosts:` y `tasks:`). Ejecuta con:
`ansible-playbook usuarios.yml -e mensaje=aprendiendo-ansible`

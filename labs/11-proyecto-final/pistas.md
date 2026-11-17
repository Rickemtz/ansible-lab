Arranca con los esqueletos: `ansible-galaxy init roles/comun`, `roles/webserver`, `roles/basedatos`. Reutiliza todo lo que puedas de los labs 07, 08 y 09.
---
Para los tags en site.yml:

```
- name: Base de datos
  hosts: db
  become: true
  roles:
    - role: basedatos
      tags: db
```
---
Para crear la base de datos de forma idempotente, primero consulta si existe:

```
- name: ¿Existe la BD tienda?
  ansible.builtin.command: mysql -N -e "SHOW DATABASES LIKE 'tienda'"
  register: bd
  changed_when: false

- name: Crear BD tienda
  ansible.builtin.command: mysql -e "CREATE DATABASE tienda"
  when: bd.stdout == ""
```

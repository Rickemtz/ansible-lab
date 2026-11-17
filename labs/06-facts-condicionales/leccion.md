# Lab 06 · Facts, condicionales y register

Tus servidores no son iguales: node1 y node2 son **Ubuntu** (usan `apt`) y node3 es **Rocky Linux**
(usa `dnf`). Ansible puede adaptarse gracias a los **facts** y a `when`.

## Facts

Al inicio de cada play, Ansible ejecuta el módulo `setup` y recolecta **facts**: datos del sistema.

```
ansible node3 -m setup -a "filter=ansible_os_family"
ansible all -m setup -a "filter=ansible_distribution*"
```

Algunos útiles: `ansible_os_family` (Debian/RedHat), `ansible_distribution`, `ansible_distribution_major_version`,
`ansible_hostname`, `ansible_default_ipv4.address`, `ansible_memtotal_mb`.

## Condicionales

```
- name: Solo en Debian/Ubuntu
  ansible.builtin.apt:
    name: htop
  when: ansible_os_family == "Debian"
```

> Dentro de `when` **no** se usan llaves `{{ }}`: ya es una expresión Jinja2.

## register

Guarda el resultado de una task en una variable para usarla después:

```
- name: ¿Existe el archivo?
  ansible.builtin.stat:
    path: /etc/algo.conf
  register: resultado

- name: Mostrarlo
  ansible.builtin.debug:
    var: resultado.stat.exists

- name: Actuar solo si existe
  ansible.builtin.debug:
    msg: "¡Sí existe!"
  when: resultado.stat.exists
```

## Tareas

Crea `condicionales.yml` para **todos** los nodos que:

1. Instale el editor vim: en la familia **Debian** el paquete se llama `vim` (usa `apt`) y en la
   familia **RedHat** se llama `vim-enhanced` (usa `dnf`). Dos tasks con `when`.
2. Cree `/etc/info_sistema` con el contenido `<distribución> <versión mayor>`, usando facts.
   Ejemplo esperado en node3: `Rocky 9`
3. Un sistema viejo dejó el archivo `/etc/app_legacy.conf` **solo en algunos** servidores.
   Usa `stat` + `register` + `when` para crear `/etc/migracion.txt` con el texto `pendiente`
   **únicamente** en los servidores donde ese archivo existe.

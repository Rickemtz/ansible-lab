Para el punto 1: dos tasks casi iguales, una con `ansible.builtin.apt` y `when: ansible_os_family == "Debian"`, otra con `ansible.builtin.dnf` y `when: ansible_os_family == "RedHat"`.
---
Para el punto 2 el contenido es `"{{ ansible_distribution }} {{ ansible_distribution_major_version }}"`.
---
Para el punto 3:

```
    - name: Buscar archivo legacy
      ansible.builtin.stat:
        path: /etc/app_legacy.conf
      register: legacy

    - name: Marcar migración
      ansible.builtin.copy:
        content: "pendiente\n"
        dest: /etc/migracion.txt
      when: legacy.stat.exists
```

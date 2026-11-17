Empieza con el esqueleto: `- name:`, `hosts: web`, `become: true` y `tasks:`. Una task por cada punto.
---
El módulo para servicios es `ansible.builtin.service` con `state: started` y `enabled: true`.
---
Para el index:

```
    - name: Página de inicio
      ansible.builtin.copy:
        content: "Servidor gestionado por Ansible"
        dest: /var/www/html/index.html
```

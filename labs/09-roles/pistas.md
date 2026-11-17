Crea los esqueletos con `ansible-galaxy init roles/comun` y `ansible-galaxy init roles/webserver`. Borra luego lo que no uses si quieres.
---
`tasks/main.yml` de un rol es solo una lista de tasks, sin `hosts:` ni `tasks:`:

```
---
- name: Paquetes comunes
  ansible.builtin.package:
    name: "{{ paquetes_comunes }}"
    state: present
```

(`package` acepta una lista directamente en `name`, no hace falta `loop`).
---
En Ubuntu, la caché de apt de un contenedor nuevo está vacía; antes del `package` añade una task con `ansible.builtin.apt: update_cache: true` y `when: ansible_os_family == "Debian"`.

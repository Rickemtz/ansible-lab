# Lab 03 · Tu primer playbook

Los comandos ad-hoc están bien para cosas rápidas, pero lo serio se escribe en **playbooks**:
archivos YAML que describen el **estado deseado** de tus servidores. Se guardan en git, se revisan y se repiten.

## Estructura

```
---
- name: Configurar servidores web     # un "play"
  hosts: web                          # a quién
  become: true                        # usar sudo en todo el play
  tasks:
    - name: Instalar un paquete       # una "task"
      ansible.builtin.apt:            # el módulo
        name: git
        state: present
        update_cache: true

    - name: Asegurar que un servicio esté corriendo
      ansible.builtin.service:
        name: cron
        state: started
        enabled: true
```

- Un playbook es una **lista de plays**; cada play tiene una **lista de tasks**.
- **La indentación importa** en YAML (usa espacios, nunca tabs).
- Escribir el nombre completo del módulo (`ansible.builtin.apt`) es buena práctica (FQCN).

Ejecutar:

```
ansible-playbook web.yml
ansible-playbook web.yml --check --diff   # simulación: qué cambiaría
ansible-playbook web.yml --syntax-check
```

## Tareas

Crea el playbook `web.yml` que, para el grupo **web**:

1. Instale `nginx` (con `update_cache: true`).
2. Asegure que el servicio `nginx` esté **iniciado** y **habilitado** al arranque.
3. Cree `/var/www/html/index.html` con el contenido exacto `Servidor gestionado por Ansible`
   (módulo `copy` con `content`).

Ejecútalo y luego ejecútalo **otra vez**: en el resumen final (`PLAY RECAP`) la segunda vez
debe decir `changed=0`. El verificador lo comprobará.

> Prueba desde un nodo: `lab ssh node1` y luego `curl localhost`

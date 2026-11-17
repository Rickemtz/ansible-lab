# Lab 07 · Templates con Jinja2

`copy` envía un archivo tal cual. `template` envía un archivo **procesado con Jinja2**: puede
llevar variables, facts, condicionales y bucles. Así una sola plantilla genera configuraciones
distintas para cada servidor.

## Sintaxis Jinja2

```
{{ variable }}                      → imprime un valor
{{ nombre | upper }}                → filtros: upper, lower, default('x'), join(', ')…
{% if condicion %} ... {% endif %}  → condicional
{% for x in lista %} ... {% endfor %}  → bucle
{# comentario #}
```

Ejemplo `templates/hosts.j2`:

```
# Generado por Ansible para {{ inventory_hostname }}
{% for h in groups['web'] %}
{{ hostvars[h]['ansible_host'] }}  {{ h }}
{% endfor %}
```

Y la task:

```
- name: Generar archivo
  ansible.builtin.template:
    src: templates/hosts.j2      # relativo al playbook
    dest: /etc/mi_hosts
    mode: "0644"
```

Variables mágicas útiles: `inventory_hostname`, `group_names` (grupos del host actual),
`groups` (todos los grupos), `hostvars` (variables de otros hosts).

## Tareas

1. En `group_vars/all.yml` define:
   - `admin_email: admin@ejemplo.local`
   - `servicios` como lista: `ssh`, `monitoreo`, `backups`
2. Crea la plantilla `templates/motd.j2` que genere **exactamente** este formato:

```
=== Bienvenido a node1 ===
IP: 172.30.0.11
Sistema: Ubuntu 24.04
Rol: WEB
Servicios:
 - ssh
 - monitoreo
 - backups
Contacto: admin@ejemplo.local
```

   - El nombre, la IP (`ansible_default_ipv4.address`) y el sistema
     (`ansible_distribution` + `ansible_distribution_version`) salen de **facts**.
   - `Rol: WEB` si el host está en el grupo web, si no `Rol: DB` (usa `{% if %}` con `group_names`).
   - La lista de servicios sale de un `{% for %}`.
3. Crea `motd.yml` que aplique la plantilla a `/etc/motd` en todos los nodos.

> Comprueba el resultado con `lab ssh node3` y `cat /etc/motd`

La primera línea de la plantilla: `=== Bienvenido a {{ inventory_hostname }} ===`
---
Para el rol, pon cada etiqueta en su propia línea:

```
{% if 'web' in group_names %}
Rol: WEB
{% else %}
Rol: DB
{% endif %}
```

Si escribes el `{% endif %}` al final de una línea de texto, Ansible se come el salto de línea que va después y te queda `Rol: WEBServicios:`. Es un error muy común.
---
Para el bucle (fíjate en el espacio inicial y el guion):

```
Servicios:
{% for s in servicios %}
 - {{ s }}
{% endfor %}
```

Jinja2 en Ansible elimina el salto de línea que sigue a una etiqueta `{% %}` (trim_blocks), por eso no salen líneas en blanco.

Para el paso 1, cuidado con las comillas: el contenido tiene espacios.

```
ansible all -m copy -a "content='Hola desde Ansible' dest=/tmp/saludo.txt"
```
---
Instalar paquetes y crear usuarios requiere root: añade `-b`.

```
ansible web -b -m apt -a "name=tree update_cache=yes"
```
---
Para los facts filtra la salida de setup:

```
ansible node3 -m setup -a "filter=ansible_distribution"
```

Luego: `echo Rocky > respuesta.txt` (o lo que te haya salido 😉).

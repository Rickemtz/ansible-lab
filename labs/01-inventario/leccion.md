# Lab 01 · Inventario y conexión

¡Bienvenido! En este laboratorio vas a conectar Ansible con tus servidores por primera vez.

## Conceptos

Ansible es **agentless**: no instala nada en los servidores, solo se conecta por **SSH** y ejecuta
módulos de Python. Para saber **a qué** servidores conectarse usa un **inventario**.

Un inventario en formato INI se ve así:

```
[grupo1]
servidorA ansible_host=10.0.0.5
servidorB ansible_host=10.0.0.6

[grupo2]
servidorC ansible_host=10.0.0.7

[todos_mis_grupos:children]
grupo1
grupo2
```

- `[grupo1]` define un **grupo** de hosts.
- `ansible_host` es la IP real; el nombre de la izquierda es un alias.
- `[algo:children]` crea un **grupo de grupos**.
- Siempre existen dos grupos implícitos: `all` (todos) y `ungrouped` (sin grupo).

En tu carpeta ya hay un `ansible.cfg` que le dice a Ansible el usuario (`ansible`), la llave SSH
y que el inventario se llama `inventory.ini`. Así no tienes que escribir eso en cada comando.

## Tus servidores

```
node1   172.30.0.11   Ubuntu 24.04
node2   172.30.0.12   Ubuntu 24.04
node3   172.30.0.13   Rocky Linux 9
```

## Tareas

1. Crea el archivo `inventory.ini` en tu carpeta de trabajo.
2. Crea el grupo `web` con `node1` y `node2`.
3. Crea el grupo `db` con `node3`.
4. Usa `ansible_host` para indicar la IP de cada uno.
5. Crea el grupo `produccion` que contenga a los grupos `web` y `db` (usa `:children`).
6. Comprueba la conexión con: `ansible all -m ping`

## Comandos útiles

```
ansible-inventory --graph        # dibuja tus grupos como árbol
ansible-inventory --list         # inventario completo en JSON
ansible web -m ping              # ping solo al grupo web
ansible all --list-hosts         # qué hosts entran en un patrón
```

> El módulo `ping` NO es un ping de red: entra por SSH y comprueba que haya Python. Si responde
> `pong`, Ansible puede gestionar ese servidor.

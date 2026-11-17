# 🧪 Ansible Lab — tu plataforma local de laboratorios

Laboratorios guiados de Ansible que corren en tu máquina, sin suscripciones.
Cada laboratorio levanta servidores reales (contenedores con systemd + SSH), te da una
lección y unas tareas, y **verifica automáticamente** tu solución.

## Inicio rápido

```bash
cd ~/ansible-lab
./lab setup          # solo la primera vez: construye imágenes y crea el comando `lab`
lab iniciar 1        # ¡a aprender!
```

## Flujo de trabajo

```
lab iniciar N   →  lee la lección  →  cd workspace/labNN  →  escribe tu código
      ↑                                                            ↓
 siguiente lab  ←  🎉  ←  lab verificar  ←  ansible-playbook ...  ←┘
                              ↓ ✘
                          lab pista
```

| Comando | Qué hace |
|---|---|
| `lab lista` | Laboratorios y progreso |
| `lab iniciar N` | Servidores nuevos + carpeta de trabajo (tu código se conserva; `--limpio` lo borra) |
| `lab leccion` | Vuelve a mostrar la lección |
| `lab pista` | Pista siguiente (progresivas) |
| `lab verificar` | Corrige automáticamente |
| `lab solucion` | Solución oficial (último recurso) |
| `lab ssh node1` | Shell dentro de un servidor para investigar |
| `lab apagar` | Apaga los servidores |

## Servidores

| Host | IP | Sistema | Grupo |
|---|---|---|---|
| node1 | 172.30.0.11 | Ubuntu 24.04 | web |
| node2 | 172.30.0.12 | Ubuntu 24.04 | web |
| node3 | 172.30.0.13 | Rocky Linux 9 | db |

Usuario `ansible` con sudo sin contraseña y la llave `.ssh/id_lab`.

## Temario

1. Inventario y conexión
2. Comandos ad-hoc
3. Tu primer playbook
4. Archivos, directorios y configuración
5. Variables, group_vars y host_vars
6. Facts, condicionales y register
7. Templates con Jinja2
8. Handlers
9. Roles
10. Ansible Vault
11. Proyecto final

## Crea tus propios laboratorios

Cada lab es una carpeta en `labs/NN-nombre/`:

```
leccion.md     # teoría + tareas (la primera línea es el título)
pistas.md      # pistas separadas por una línea con ---
check.py       # def check(c): ... (y opcional def prepare(c): ...)
files/         # archivos iniciales que se copian a la carpeta de trabajo
solucion/      # solución oficial (+ comandos.sh opcional)
```

Dentro de `check.py` tienes: `c.exists()`, `c.read()`, `c.node_ok(nodo, cmd)`,
`c.node_out(nodo, cmd)`, `c.run([...])`, `c.playbook()`, `c.idempotent()`, `c.check(desc, ok, detalle)`
y `c.require(...)`. Prueba un lab con su solución: `lab _autotest N`.

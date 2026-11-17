NODES = ["node1", "node2", "node3"]


def check(c):
    for n in NODES:
        out = c.node_out(n, "cat /tmp/saludo.txt 2>/dev/null")
        c.check(f"{n}: /tmp/saludo.txt contiene 'Hola desde Ansible'", out == "Hola desde Ansible",
                f"contenido actual: {out!r}" if out else "el archivo no existe")
    for n in ("node1", "node2"):
        c.check(f"{n}: el paquete tree está instalado", c.node_ok(n, "dpkg -s tree"))
    c.check("node3: tree NO se instaló (no es del grupo web)", not c.node_ok("node3", "rpm -q tree"))
    for n in NODES:
        c.check(f"{n}: existe el usuario deploy", c.node_ok(n, "id deploy"))
    ans = c.read("respuesta.txt").strip()
    c.check("respuesta.txt tiene la distribución de node3", ans.lower() == "rocky",
            f"escribiste: {ans!r}" if ans else "no existe respuesta.txt o está vacío")

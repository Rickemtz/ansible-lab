NODES = ["node1", "node2", "node3"]


def check(c):
    for f in ("roles/comun/tasks/main.yml", "roles/comun/defaults/main.yml",
              "roles/webserver/tasks/main.yml", "roles/webserver/handlers/main.yml",
              "roles/webserver/defaults/main.yml", "roles/webserver/templates/sitio.conf.j2",
              "roles/webserver/templates/index.html.j2", "site.yml"):
        c.check(f"Existe {f}", c.exists(f))
    c.check("defaults de webserver define nginx_puerto",
            "nginx_puerto" in c.yaml_text("roles/webserver/defaults/main.yml"))
    c.check("defaults de comun define paquetes_comunes",
            "paquetes_comunes" in c.yaml_text("roles/comun/defaults/main.yml"))
    site = c.yaml_text("site.yml")
    c.check("site.yml usa roles (no tasks sueltas)", "roles" in site and "comun" in site and "webserver" in site)
    c.require("Todo lo anterior está bien", all(r[1] for r in c.results))
    for n in NODES:
        q = "rpm -q" if n == "node3" else "dpkg -s"
        c.check(f"{n}: tree y wget instalados", c.node_ok(n, f"{q} tree && {q} wget"))
        c.check(f"{n}: /etc/gestionado_por = ansible", c.node_out(n, "cat /etc/gestionado_por 2>/dev/null") == "ansible")
    for n in ("node1", "node2"):
        body = c.node_out(n, "curl -s localhost:8081")
        c.check(f"{n}: nginx responde en 8081 con 'Hola desde {n}'", f"Hola desde {n}" in body, f"respuesta: {body[:120]!r}")
    c.check("node3: sin nginx", not c.node_ok("node3", "rpm -q nginx"))
    c.idempotent("site.yml")

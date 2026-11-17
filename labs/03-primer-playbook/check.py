def check(c):
    c.require("Existe web.yml", c.exists("web.yml"))
    rc, out = c.run(["ansible-playbook", "web.yml", "--syntax-check"])
    c.require("web.yml tiene sintaxis válida", rc == 0, out[-800:])
    for n in ("node1", "node2"):
        c.check(f"{n}: nginx instalado", c.node_ok(n, "dpkg -s nginx"))
        c.check(f"{n}: nginx activo", c.node_out(n, "systemctl is-active nginx") == "active")
        c.check(f"{n}: nginx habilitado al arranque", c.node_out(n, "systemctl is-enabled nginx") == "enabled")
        body = c.node_out(n, "curl -s localhost")
        c.check(f"{n}: curl localhost muestra 'Servidor gestionado por Ansible'",
                body.strip() == "Servidor gestionado por Ansible", f"respuesta: {body[:120]!r}")
    c.check("node3 no tiene nginx (no es del grupo web)", not c.node_ok("node3", "rpm -q nginx"))
    c.idempotent("web.yml")

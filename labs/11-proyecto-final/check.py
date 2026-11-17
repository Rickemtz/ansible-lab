import re

NODES = ["node1", "node2", "node3"]


def check(c):
    c.require("Existe site.yml", c.exists("site.yml"))
    for r in ("comun", "webserver", "basedatos"):
        c.check(f"Existe el rol {r}", c.exists(f"roles/{r}/tasks/main.yml"))
    rc, out = c.run(["ansible-playbook", "site.yml", "--list-tags"])
    c.require("site.yml es válido", rc == 0, out[-600:])
    tags = set(re.findall(r"[\w-]+", " ".join(re.findall(r"TAGS: \[(.*?)\]", out))))
    c.check("Existen los tags comun, web y db", {"comun", "web", "db"} <= tags, f"tags: {sorted(tags)}")
    for n in NODES:
        print(f"  {n}")
        for u in ("ana", "luis"):
            c.check(f"  usuario {u} con /bin/bash", c.node_out(n, f"getent passwd {u} | cut -d: -f7") == "/bin/bash")
        q = "rpm -q" if n == "node3" else "dpkg -s"
        c.check("  tree instalado", c.node_ok(n, f"{q} tree"))
        c.check(f"  /etc/motd contiene 'Servidor: {n}'", c.node_ok(n, f"grep -q 'Servidor: {n}' /etc/motd"))
    for n in ("node1", "node2"):
        body = c.node_out(n, "curl -s localhost:80")
        c.check(f"{n}: la web responde 'Tienda en {n}'", f"Tienda en {n}" in body, f"respuesta: {body[:120]!r}")
        c.check(f"{n}: nginx habilitado", c.node_out(n, "systemctl is-enabled nginx") == "enabled")
    c.check("node3: mariadb activo y habilitado",
            c.node_out("node3", "systemctl is-active mariadb; systemctl is-enabled mariadb").split() == ["active", "enabled"])
    c.check("node3: existe la base de datos tienda",
            c.node_out("node3", "mysql -N -e \"SHOW DATABASES LIKE 'tienda'\"") == "tienda")
    c.check("node3 no tiene nginx / web no tiene mariadb",
            not c.node_ok("node3", "rpm -q nginx") and not c.node_ok("node1", "dpkg -s mariadb-server"))
    rc, out = c.playbook("site.yml", "--tags", "web")
    ran = sorted(set(re.findall(r"^TASK \[(\w+) : ", out, re.M)))
    c.check("--tags web solo ejecuta el rol webserver", rc == 0 and ran == ["webserver"],
            f"roles ejecutados: {ran}" if rc == 0 else out[-600:])
    c.idempotent("site.yml")

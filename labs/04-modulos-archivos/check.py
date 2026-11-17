NODES = ["node1", "node2", "node3"]


def prepare(c):
    for n in NODES:
        c.node_setup(n, "echo 'APP_ENV=desarrollo' >> /etc/environment && echo error > /tmp/basura.log")


def check(c):
    c.require("Existe archivos.yml", c.exists("archivos.yml"))
    expected = open(c.path("config.ini")).read()
    for n in NODES:
        print(f"  {n}")
        st = c.node_out(n, "stat -c '%U %a %F' /opt/miapp 2>/dev/null")
        c.check("  /opt/miapp es directorio root 755", st == "root 755 directory", f"actual: {st or 'no existe'}")
        cfg = c.node_out(n, "cat /opt/miapp/config.ini 2>/dev/null")
        c.check("  /opt/miapp/config.ini copiado", cfg.strip() == expected.strip())
        c.check("  config.ini con permisos 640", c.node_out(n, "stat -c %a /opt/miapp/config.ini 2>/dev/null") == "640")
        c.check("  /etc/miapp.ini es enlace a /opt/miapp/config.ini",
                c.node_out(n, "readlink /etc/miapp.ini") == "/opt/miapp/config.ini")
        env = c.node_out(n, "grep '^APP_ENV=' /etc/environment")
        c.check("  /etc/environment tiene una sola línea APP_ENV=produccion", env == "APP_ENV=produccion",
                f"líneas encontradas:\n{env}")
        c.check("  /tmp/basura.log eliminado", not c.node_ok(n, "test -e /tmp/basura.log"))
    c.idempotent("archivos.yml")

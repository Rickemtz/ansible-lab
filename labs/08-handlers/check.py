WEB = ["node1", "node2"]


def check(c):
    c.require("Existe nginx.yml", c.exists("nginx.yml"))
    txt = c.yaml_text("nginx.yml")
    c.check("nginx.yml define handlers y usa notify", "handlers" in txt and "notify" in txt)
    c.check("La plantilla del sitio usa {{ nginx_puerto }}", "nginx_puerto" in c.read("templates/sitio.conf.j2"))
    for n in WEB:
        body = c.node_out(n, "curl -s localhost:8080")
        c.check(f"{n}: responde en el puerto 8080 con 'Hola desde {n}'", f"Hola desde {n}" in body,
                f"respuesta: {body[:150]!r}")
        c.check(f"{n}: ya NO escucha en el puerto 80", not c.node_ok(n, "curl -s -o /dev/null localhost:80"))
        c.check(f"{n}: nginx habilitado", c.node_out(n, "systemctl is-enabled nginx") == "enabled")
    print("  (estropeando la configuración de nginx a propósito…)")
    for n in WEB:
        c.node(n, "sed -i 's/8080/9999/g' /etc/nginx/sites-available/default && systemctl restart nginx")
    rc, out = c.playbook("nginx.yml")
    c.check("Al corregir la config, el handler se ejecutó (RUNNING HANDLER)",
            rc == 0 and "RUNNING HANDLER" in out, out[-600:])
    c.check("Tras el handler, nginx volvió a responder en 8080",
            all("Hola desde" in c.node_out(n, "curl -s localhost:8080") for n in WEB))
    rc, out = c.playbook("nginx.yml")
    c.check("Sin cambios, el handler NO se ejecuta", rc == 0 and "RUNNING HANDLER" not in out)
    c.idempotent("nginx.yml")

"""Motor de la plataforma de laboratorios de Ansible."""
import importlib.util
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
LABS_DIR = os.path.join(ROOT, "labs")
WS_DIR = os.path.join(ROOT, "workspace")
STATE_FILE = os.path.join(ROOT, ".progreso.json")
KEY = os.path.join(ROOT, ".ssh", "id_lab")
NETWORK = "ansible-lab-net"
SUBNET = "172.30.0.0/24"
NODES = [
    # nombre, ip, imagen
    ("node1", "172.30.0.11", "ansible-lab/ubuntu"),
    ("node2", "172.30.0.12", "ansible-lab/ubuntu"),
    ("node3", "172.30.0.13", "ansible-lab/rocky"),
]
PREFIX = "alab-"

# ---------------------------------------------------------------- colores
TTY = sys.stdout.isatty()


def _c(code):
    return (lambda s: f"\033[{code}m{s}\033[0m") if TTY else (lambda s: s)


bold, dim, red, green, yellow, blue, cyan, magenta = (
    _c("1"), _c("2"), _c("31"), _c("32"), _c("33"), _c("34"), _c("36"), _c("35"))


def info(msg):
    print(f"{cyan('›')} {msg}")


def die(msg):
    print(f"{red('✘')} {msg}")
    sys.exit(1)


# ---------------------------------------------------------------- markdown
def render_md(text):
    out, in_code = [], False
    for line in text.splitlines():
        if line.startswith("```"):
            in_code = not in_code
            out.append(dim("  ┌" + "─" * 60) if in_code else dim("  └" + "─" * 60))
            continue
        if in_code:
            out.append(dim("  │ ") + yellow(line))
            continue
        if line.startswith("# "):
            out.append("\n" + bold(magenta("█ " + line[2:])) + "\n")
            continue
        if line.startswith("## "):
            out.append("\n" + bold(cyan(line[3:])))
            out.append(cyan("─" * len(line[3:])))
            continue
        if line.startswith("### "):
            out.append(bold(line[4:]))
            continue
        if line.startswith("> "):
            out.append(blue("  ▌ ") + _inline(line[2:]))
            continue
        m = re.match(r"^(\s*)[-*] (.*)", line)
        if m:
            out.append(f"{m.group(1)}  • {_inline(m.group(2))}")
            continue
        out.append(_inline(line))
    return "\n".join(out)


def _inline(s):
    s = re.sub(r"`([^`]+)`", lambda m: yellow(m.group(1)), s)
    s = re.sub(r"\*\*([^*]+)\*\*", lambda m: bold(m.group(1)), s)
    return s


def page(text):
    if TTY and shutil.which("less"):
        p = subprocess.Popen(["less", "-R", "-F", "-X"], stdin=subprocess.PIPE)
        try:
            p.communicate(text.encode())
        except (BrokenPipeError, KeyboardInterrupt):
            pass
    else:
        print(text)


# ---------------------------------------------------------------- estado
def load_state():
    try:
        with open(STATE_FILE) as f:
            return json.load(f)
    except (OSError, ValueError):
        return {"actual": None, "completados": [], "pistas": {}}


def save_state(st):
    with open(STATE_FILE, "w") as f:
        json.dump(st, f, indent=2)


# ---------------------------------------------------------------- labs
def all_labs():
    labs = []
    for d in sorted(os.listdir(LABS_DIR)):
        p = os.path.join(LABS_DIR, d)
        m = re.match(r"^(\d+)-", d)
        if m and os.path.isfile(os.path.join(p, "leccion.md")):
            with open(os.path.join(p, "leccion.md")) as f:
                title = f.readline().lstrip("# ").strip()
            labs.append({"id": m.group(1), "dir": p, "title": title, "slug": d})
    return labs


def find_lab(arg):
    if arg is None:
        st = load_state()
        if not st.get("actual"):
            die("No hay un laboratorio activo. Usa: lab iniciar 1")
        arg = st["actual"]
    num = str(arg).zfill(2)
    for lab in all_labs():
        if lab["id"] == num:
            return lab
    die(f"No existe el laboratorio {arg}. Usa: lab lista")


def ws_path(lab):
    return os.path.join(WS_DIR, "lab" + lab["id"])


def load_module(lab):
    path = os.path.join(lab["dir"], "check.py")
    spec = importlib.util.spec_from_file_location("check_" + lab["id"], path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ---------------------------------------------------------------- docker
def sh(cmd, check=False, capture=True, timeout=None, cwd=None, env=None):
    r = subprocess.run(cmd, shell=isinstance(cmd, str), capture_output=capture, text=True,
                       timeout=timeout, cwd=cwd, env=env)
    if check and r.returncode != 0:
        die(f"Falló: {cmd}\n{r.stdout}{r.stderr}")
    return r


def ensure_setup(force_build=False):
    if not shutil.which("docker"):
        die("Docker no está instalado.")
    if sh("docker info").returncode != 0:
        die("No puedo hablar con Docker. ¿Está corriendo el servicio? (sudo systemctl start docker)")
    if not os.path.exists(KEY):
        info("Generando llave SSH del laboratorio…")
        os.makedirs(os.path.dirname(KEY), exist_ok=True)
        sh(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-C", "ansible-lab", "-f", KEY], check=True)
        force_build = True
    shutil.copy(KEY + ".pub", os.path.join(ROOT, "docker", "id_lab.pub"))
    for distro in ("ubuntu", "rocky"):
        img = f"ansible-lab/{distro}"
        if force_build or sh(["docker", "image", "inspect", img]).returncode != 0:
            info(f"Construyendo imagen {img} (solo la primera vez, puede tardar)…")
            r = sh(["docker", "build", "-t", img, "-f", os.path.join(ROOT, "docker", f"Dockerfile.{distro}"),
                    os.path.join(ROOT, "docker")], capture=False)
            if r.returncode != 0:
                die("No se pudo construir la imagen.")
    if sh(["docker", "network", "inspect", NETWORK]).returncode != 0:
        sh(["docker", "network", "create", "--subnet", SUBNET, NETWORK], check=True)


def destroy_nodes():
    names = [PREFIX + n for n, _, _ in NODES]
    sh(["docker", "rm", "-f", *names])


def create_nodes():
    destroy_nodes()
    for name, ip, img in NODES:
        sh(["docker", "run", "-d", "--name", PREFIX + name, "--hostname", name,
            "--network", NETWORK, "--ip", ip,
            # SIN --privileged: los nodos no deben ver las terminales ni dispositivos del equipo
            "--cgroupns=private", "--cap-add", "SYS_ADMIN",
            "--tmpfs", "/run", "--tmpfs", "/run/lock", "--label", "ansible-lab=1", img], check=True)
    deadline = time.time() + 60
    pending = {ip for _, ip, _ in NODES}
    while pending and time.time() < deadline:
        for ip in list(pending):
            try:
                with socket.create_connection((ip, 22), timeout=1) as s:
                    if s.recv(16).startswith(b"SSH-"):
                        pending.discard(ip)
            except OSError:
                pass
        time.sleep(0.5)
    if pending:
        die(f"Los nodos no respondieron por SSH: {', '.join(sorted(pending))}")


def nodes_running():
    r = sh(["docker", "ps", "--filter", "label=ansible-lab=1", "--format", "{{.Names}}"])
    return sorted(r.stdout.split())


def write_ansible_cfg(ws):
    with open(os.path.join(ws, "ansible.cfg"), "w") as f:
        f.write(f"""# Configuración del laboratorio (no necesitas modificarla)
[defaults]
inventory = inventory.ini
remote_user = ansible
private_key_file = {KEY}
host_key_checking = False
interpreter_python = auto_silent
deprecation_warnings = False
retry_files_enabled = False
stdout_callback = default

[ssh_connection]
ssh_args = -o ControlMaster=auto -o ControlPersist=60s -o UserKnownHostsFile=/dev/null -o StrictHostKeyChecking=no
""")


# ---------------------------------------------------------------- contexto de verificación
class Ctx:
    def __init__(self, lab, verbose=False):
        self.lab = lab
        self.ws = ws_path(lab)
        self.results = []
        self.verbose = verbose
        self.env = dict(os.environ, ANSIBLE_CONFIG=os.path.join(self.ws, "ansible.cfg"),
                        ANSIBLE_NOCOLOR="1", ANSIBLE_FORCE_COLOR="0", ANSIBLE_DEPRECATION_WARNINGS="0")

    # --- archivos del workspace
    def path(self, rel):
        return os.path.join(self.ws, rel)

    def exists(self, rel):
        return os.path.exists(self.path(rel))

    def read(self, rel):
        try:
            with open(self.path(rel)) as f:
                return f.read()
        except OSError:
            return ""

    def yaml_text(self, rel):
        """Texto del archivo sin comentarios (para buscar palabras clave)."""
        return "\n".join(l.split("#", 1)[0] for l in self.read(rel).splitlines())

    # --- nodos
    def node(self, node, cmd):
        r = sh(["docker", "exec", PREFIX + node, "bash", "-c", cmd])
        return r.returncode, (r.stdout + r.stderr).strip()

    def node_ok(self, node, cmd):
        return self.node(node, cmd)[0] == 0

    def node_out(self, node, cmd):
        return self.node(node, cmd)[1]

    def node_setup(self, node, cmd):
        rc, out = self.node(node, cmd)
        if rc != 0:
            die(f"Preparación falló en {node}: {out}")

    # --- ansible local
    def run(self, args, timeout=600):
        r = sh(args, cwd=self.ws, env=self.env, timeout=timeout)
        return r.returncode, r.stdout + r.stderr

    def playbook(self, pb, *extra):
        return self.run(["ansible-playbook", pb, *extra])

    @staticmethod
    def recap(out):
        """Devuelve {host: {'ok':n,'changed':n,'failed':n,'unreachable':n}} del PLAY RECAP."""
        res = {}
        for m in re.finditer(r"^(\S+)\s+:\s+ok=(\d+)\s+changed=(\d+)\s+unreachable=(\d+)\s+failed=(\d+)",
                             out, re.M):
            res[m.group(1)] = {"ok": int(m.group(2)), "changed": int(m.group(3)),
                               "unreachable": int(m.group(4)), "failed": int(m.group(5))}
        return res

    def idempotent(self, pb, *extra, desc=None):
        info(f"Ejecutando {pb} otra vez para comprobar idempotencia…")
        rc, out = self.playbook(pb, *extra)
        rec = self.recap(out)
        changed = {h: v["changed"] for h, v in rec.items() if v["changed"]}
        ok = rc == 0 and rec and not changed
        detail = None
        if rc != 0:
            detail = "el playbook falló:\n" + _tail(out)
        elif changed:
            detail = "hubo cambios en la 2ª ejecución: " + ", ".join(f"{h} changed={n}" for h, n in changed.items())
        self.check(desc or f"{pb} es idempotente (2ª ejecución con changed=0)", ok, detail)
        return ok

    # --- registrar resultados
    def check(self, desc, ok, detail=None):
        ok = bool(ok)
        self.results.append((desc, ok, detail))
        mark = green("✔") if ok else red("✘")
        print(f"  {mark} {desc}")
        if not ok and detail:
            for l in str(detail).splitlines()[:15]:
                print(dim(f"      {l}"))
        return ok

    def require(self, desc, ok, detail=None):
        """Como check, pero si falla detiene la verificación (las demás dependen de esta)."""
        if not self.check(desc, ok, detail):
            raise _Stop()


class _Stop(Exception):
    pass


def _tail(out, n=12):
    lines = [l for l in out.strip().splitlines() if l.strip()]
    return "\n".join(lines[-n:])


# ---------------------------------------------------------------- comandos
def cmd_setup(args):
    ensure_setup(force_build="--rebuild" in args)
    bindir = os.path.expanduser("~/.local/bin")
    os.makedirs(bindir, exist_ok=True)
    link = os.path.join(bindir, "lab")
    if not os.path.exists(link):
        os.symlink(os.path.join(ROOT, "lab"), link)
    print(green("✔ Todo listo.") + " Empieza con: " + bold("lab iniciar 1"))


def cmd_list(args):
    st = load_state()
    print(bold("\n  Laboratorios de Ansible\n"))
    for lab in all_labs():
        done = lab["id"] in st["completados"]
        cur = lab["id"] == st.get("actual")
        mark = green("✔") if done else (yellow("▶") if cur else dim("○"))
        title = bold(lab["title"]) if cur else lab["title"]
        print(f"  {mark} {lab['id']}  {title}")
    n, total = len(st["completados"]), len(all_labs())
    bar = "█" * n + "░" * (total - n)
    print(f"\n  Progreso: {green(bar)} {n}/{total}\n")


def cmd_start(args):
    if not args:
        die("Indica el número: lab iniciar 3")
    lab = find_lab(args[0])
    clean = "--limpio" in args
    ensure_setup()
    info(f"Preparando {bold(lab['title'])}")
    info("Creando servidores nuevos: node1, node2 (Ubuntu) y node3 (Rocky Linux)…")
    create_nodes()

    ws = ws_path(lab)
    if clean and os.path.exists(ws):
        shutil.rmtree(ws)
    os.makedirs(ws, exist_ok=True)
    files = os.path.join(lab["dir"], "files")
    if os.path.isdir(files):
        for base, _, fnames in os.walk(files):
            for fn in fnames:
                src = os.path.join(base, fn)
                dst = os.path.join(ws, os.path.relpath(src, files))
                if not os.path.exists(dst):
                    os.makedirs(os.path.dirname(dst), exist_ok=True)
                    shutil.copy(src, dst)
    write_ansible_cfg(ws)

    mod = load_module(lab)
    if hasattr(mod, "prepare"):
        info("Preparando el escenario…")
        mod.prepare(Ctx(lab))

    st = load_state()
    st["actual"] = lab["id"]
    save_state(st)
    print(green("✔ Laboratorio listo.\n"))
    print(f"  Tu carpeta de trabajo:  {bold(ws)}")
    print(f"  Entra con:              {bold('cd ' + ws)}\n")
    print(f"  {dim('Comandos:')} lab leccion · lab pista · lab verificar · lab solucion · lab ssh node1\n")
    if TTY:
        input(dim("  Pulsa Enter para leer la lección…"))
        cmd_show([lab["id"]])


def cmd_show(args):
    lab = find_lab(args[0] if args else None)
    with open(os.path.join(lab["dir"], "leccion.md")) as f:
        text = f.read()
    footer = (f"\n{dim('─' * 64)}\n  Carpeta: {bold(ws_path(lab))}\n"
              f"  Cuando termines: {bold('lab verificar')}   ·   ¿Atorado?: {bold('lab pista')}\n")
    page(render_md(text) + "\n" + footer)


def cmd_hint(args):
    lab = find_lab(None)
    path = os.path.join(lab["dir"], "pistas.md")
    hints = [h.strip() for h in open(path).read().split("\n---\n") if h.strip()]
    st = load_state()
    n = st["pistas"].get(lab["id"], 0)
    if "--todas" in args:
        n = len(hints) - 1
    elif n >= len(hints):
        print(yellow("Ya viste todas las pistas. Si sigues atorado: lab solucion"))
        n = len(hints) - 1
    for i in range(0 if "--todas" in args else n, n + 1):
        print(bold(yellow(f"\n💡 Pista {i + 1}/{len(hints)}")))
        print(render_md(hints[i]))
    st["pistas"][lab["id"]] = min(n + 1, len(hints))
    save_state(st)
    print()


def cmd_check(args):
    lab = find_lab(None)
    if len(nodes_running()) < len(NODES):
        die("Los nodos no están corriendo. Reinicia el laboratorio: lab iniciar " + lab["id"]
            + "  (tu carpeta de trabajo se conserva)")
    print(bold(f"\n🔎 Verificando {lab['title']}\n"))
    ctx = Ctx(lab)
    try:
        load_module(lab).check(ctx)
    except _Stop:
        print(dim("\n  (Se detuvo la verificación: corrige lo anterior primero)"))
    ok = ctx.results and all(r[1] for r in ctx.results)
    n_ok = sum(1 for r in ctx.results if r[1])
    print()
    if ok:
        st = load_state()
        if lab["id"] not in st["completados"]:
            st["completados"].append(lab["id"])
            st["completados"].sort()
        save_state(st)
        print(green(bold(f"🎉 ¡Laboratorio completado! ({n_ok}/{len(ctx.results)})")))
        nxt = [l for l in all_labs() if l["id"] > lab["id"]]
        if nxt:
            print(f"   Siguiente: {bold('lab iniciar ' + str(int(nxt[0]['id'])))}  →  {nxt[0]['title']}\n")
        else:
            print("   Terminaste todos los laboratorios. ¡Eres oficialmente peligroso con Ansible! 🚀\n")
        return 0
    print(yellow(f"Vas {n_ok}/{len(ctx.results)}. Corrige lo marcado con ✘ y vuelve a ejecutar: lab verificar"))
    print(dim("   ¿Necesitas ayuda? lab pista\n"))
    return 1


def cmd_solution(args):
    lab = find_lab(None)
    if TTY and "-y" not in args:
        ans = input(yellow("¿Seguro que quieres ver la solución? Intenta antes con 'lab pista' (s/N): "))
        if ans.strip().lower() not in ("s", "si", "sí", "y"):
            return
    sol = os.path.join(lab["dir"], "solucion")
    parts = []
    notes = os.path.join(lab["dir"], "solucion.md")
    if os.path.exists(notes):
        parts.append(open(notes).read())
    for base, _, fnames in sorted(os.walk(sol)):
        for fn in sorted(fnames):
            p = os.path.join(base, fn)
            rel = os.path.relpath(p, sol)
            if rel == "comandos.sh":
                continue
            parts.append(f"### 📄 {rel}\n```\n{open(p).read().rstrip()}\n```")
    page(render_md("# Solución · " + lab["title"] + "\n\n" + "\n\n".join(parts)))


def cmd_ssh(args):
    node = args[0] if args else "node1"
    if node not in [n for n, _, _ in NODES]:
        die("Nodos válidos: node1, node2, node3")
    os.execvp("docker", ["docker", "exec", "-it", PREFIX + node, "bash", "-l"])


def cmd_stop(args):
    destroy_nodes()
    print(green("✔ Servidores apagados.") + " Tu trabajo se conserva en " + WS_DIR)


def cmd_status(args):
    st = load_state()
    running = nodes_running()
    print(f"  Lab actual: {bold(st.get('actual') or '-')}")
    print(f"  Nodos:      {', '.join(n.replace(PREFIX, '') for n in running) or red('apagados')}")
    for n, ip, img in NODES:
        print(dim(f"     {n:6} {ip:13} {img}"))


def cmd_reset(args):
    if TTY and input(red("¿Borrar TODO tu progreso? (s/N): ")).strip().lower() not in ("s", "si", "sí"):
        return
    save_state({"actual": None, "completados": [], "pistas": {}})
    print("Progreso reiniciado.")


def cmd_autotest(args):
    """Uso interno: aplica la solución oficial y verifica (para probar la plataforma)."""
    lab = find_lab(args[0])
    global TTY
    TTY = False
    cmd_start([lab["id"], "--limpio"])
    ws = ws_path(lab)
    sol = os.path.join(lab["dir"], "solucion")
    for base, _, fnames in os.walk(sol):
        for fn in fnames:
            src = os.path.join(base, fn)
            dst = os.path.join(ws, os.path.relpath(src, sol))
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy(src, dst)
    if os.path.exists(os.path.join(ws, "comandos.sh")):
        env = dict(os.environ, ANSIBLE_CONFIG=os.path.join(ws, "ansible.cfg"))
        r = sh(["bash", "-e", "comandos.sh"], cwd=ws, env=env)
        if r.returncode != 0:
            print(r.stdout[-3000:], r.stderr[-3000:])
            die("comandos.sh falló")
    return cmd_check([])


HELP = f"""
{bold('lab')} — tu plataforma personal de laboratorios de Ansible

  {bold('lab setup')}              Prepara todo (imágenes Docker, red, llave SSH)
  {bold('lab lista')}              Lista los laboratorios y tu progreso
  {bold('lab iniciar N')}          Inicia el laboratorio N con servidores nuevos
                         (añade --limpio para borrar también tu carpeta)
  {bold('lab leccion')}            Vuelve a mostrar la lección actual
  {bold('lab pista')}              Muestra la siguiente pista (--todas para verlas todas)
  {bold('lab verificar')}          Revisa automáticamente tu solución
  {bold('lab solucion')}           Muestra la solución (¡último recurso!)
  {bold('lab ssh node1')}          Abre una terminal dentro de un servidor
  {bold('lab estado')}             Muestra el estado de los servidores
  {bold('lab apagar')}             Apaga los servidores (libera memoria)
  {bold('lab reiniciar-progreso')} Borra tu progreso
"""

COMMANDS = {
    "setup": cmd_setup, "instalar": cmd_setup,
    "lista": cmd_list, "list": cmd_list, "ls": cmd_list,
    "iniciar": cmd_start, "start": cmd_start,
    "leccion": cmd_show, "lección": cmd_show, "show": cmd_show,
    "pista": cmd_hint, "hint": cmd_hint,
    "verificar": cmd_check, "check": cmd_check,
    "solucion": cmd_solution, "solución": cmd_solution, "solution": cmd_solution,
    "ssh": cmd_ssh,
    "estado": cmd_status, "status": cmd_status,
    "apagar": cmd_stop, "stop": cmd_stop,
    "reiniciar-progreso": cmd_reset,
    "_autotest": cmd_autotest,
}


def main(argv):
    if not argv or argv[0] in ("-h", "--help", "ayuda", "help"):
        print(HELP)
        return 0
    fn = COMMANDS.get(argv[0])
    if not fn:
        print(red(f"Comando desconocido: {argv[0]}"))
        print(HELP)
        return 1
    try:
        return fn(argv[1:]) or 0
    except KeyboardInterrupt:
        print()
        return 130

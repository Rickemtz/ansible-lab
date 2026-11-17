# Lab 10 · Ansible Vault: secretos cifrados

Contraseñas, tokens y llaves **nunca** deben quedar en texto plano en git. **Ansible Vault**
cifra archivos (o valores sueltos) con AES-256 y Ansible los descifra al vuelo al ejecutar.

## Comandos

```
ansible-vault create secretos.yml        # crear cifrado (abre tu $EDITOR)
ansible-vault encrypt secretos.yml       # cifrar uno existente
ansible-vault view secretos.yml          # ver
ansible-vault edit secretos.yml          # editar
ansible-vault decrypt secretos.yml       # descifrar (¡cuidado!)
ansible-vault rekey secretos.yml         # cambiar la contraseña
ansible-vault encrypt_string 'valor' --name 'mi_var'   # cifrar un solo valor
```

Para no escribir la contraseña cada vez se usa un archivo de contraseña (que **jamás** se sube a git):

```
echo 'MiClaveVault' > .vault_pass && chmod 600 .vault_pass
ansible-playbook app.yml --vault-password-file .vault_pass
# o interactivo:  ansible-playbook app.yml --ask-vault-pass
```

Para cargar el archivo cifrado en un play:

```
- hosts: db
  vars_files:
    - secretos.yml
```

Y `no_log: true` en una task evita que el secreto aparezca en la salida o los logs.

## Tareas

1. Crea `.vault_pass` con la contraseña que quieras y permisos `600`.
2. Crea `secretos.yml` **cifrado** con Vault, que contenga:
   - `db_password` (el valor que tú quieras)
   - `api_token` (el valor que tú quieras)
3. Crea `app.yml` para el grupo **db** que:
   - Cargue `secretos.yml` con `vars_files`.
   - Cree el directorio `/etc/miapp`.
   - Cree `/etc/miapp/db.conf` con dueño `root`, permisos `0600` y este contenido:

```
usuario=app
password=<tu db_password>
token=<tu api_token>
```

   - Usa `no_log: true` en la task que escribe ese archivo.
4. Ejecútalo con `--vault-password-file .vault_pass`.

> Haz la prueba: `cat secretos.yml` debe verse como un bloque de números ilegible.

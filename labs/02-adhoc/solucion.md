```
ansible all -m copy -a "content='Hola desde Ansible' dest=/tmp/saludo.txt"
ansible web -b -m apt -a "name=tree update_cache=yes"
ansible all -b -m user -a "name=deploy"
ansible node3 -m setup -a "filter=ansible_distribution"
echo Rocky > respuesta.txt
```

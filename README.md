# Ansible Connection Plugin Inspired by RFC 1149

This project started as a random idea after I built an Ansible connection plugin and realized how flexible Ansible’s architecture is. It became a fun experiment to better understand the power of its plugin model and execution flow.

## Install Ansible

### Ubuntu

```
$ sudo apt update
$ sudo apt install software-properties-common
$ sudo add-apt-repository --yes --update ppa:ansible/ansible
$ sudo apt install ansible-core
```

## Create inventory
```
lost_city:
  hosts:
    station_alpha:
      name: "Station alpha"
```


## List managed nodes inventory

```
ansible-inventory --list -i hosts/
```

## Build collection

```
ansible-galaxy collection build --force
ansible-galaxy collection install useless-ipoac-1.0.0.tar.gz --force --force-with-deps
```


## Create a playbook


## Run without pigeons
It is necessary to run the server that will mock the pigeons.

```
python3 etc/managed_node_server_udp.py
```


## Run playbook

```
ansible-playbook -vvv shell_commands.yml -i example/hosts/
ansible-playbook -vvv example/check_ngnix.yml -i example/hosts/
```


## TODO
- Add mechanism to print, and scan the letters. Typing letters are error prone.
- Make automation to feed pigeons.
- Make automation to load pigeons.
- Enhance security (letters could be encrypted).
- Enhance robustness (send more pigeons at once)
- Enhance performance (give more food to pigeons).
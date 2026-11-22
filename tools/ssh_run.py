#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Run a shell command on the NAS over SSH and print stdout/stderr.

Usage: python ssh_run.py [--sudo] <command>
"""
import sys
import paramiko

HOST = "192.168.0.105"
USER = "moyu"
PWD = "moyu.nas2003"


def shell_quote(s):
    return "'" + s.replace("'", "'\\''") + "'"


def main():
    args = [a for a in sys.argv[1:]]
    sudo = False
    while args and args[0] in ("--sudo", "-s"):
        sudo = True
        args.pop(0)
    cmd = " ".join(args)
    if sudo:
        cmd = "sudo -S -p '' bash -c %s" % shell_quote(cmd)
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    client.connect(HOST, port=22, username=USER, password=PWD, timeout=15,
                   allow_agent=False, look_for_keys=False)
    stdin, stdout, stderr = client.exec_command(cmd, timeout=180)
    if sudo:
        stdin.write(PWD + "\n")
        stdin.flush()
    out = stdout.read().decode("utf-8", "replace")
    err = stderr.read().decode("utf-8", "replace")
    rc = stdout.channel.recv_exit_status()
    sys.stdout.write(out)
    if err.strip():
        sys.stdout.write("\n--- STDERR ---\n" + err)
    sys.stdout.write("\n--- RC=%d ---\n" % rc)
    client.close()


if __name__ == "__main__":
    main()

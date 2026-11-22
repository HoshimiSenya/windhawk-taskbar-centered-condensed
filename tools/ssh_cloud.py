#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Run a command on the cloud server over SSH using the KEY.pem key.

Usage: python ssh_cloud.py [--sudo] <command>
"""
import sys
import paramiko

HOST = "121.40.224.238"
KEY = r"D:\VC_Project\KEY\KEY.pem"
USERS = ["root", "ubuntu", "ecs-user", "admin"]


def try_connect():
    key = paramiko.RSAKey.from_private_key_file(KEY)
    last_err = None
    for user in USERS:
        try:
            c = paramiko.SSHClient()
            c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            c.connect(HOST, port=22, username=user, pkey=key, timeout=15,
                      allow_agent=False, look_for_keys=False)
            return c, user
        except paramiko.ssh_exception.AuthenticationException as e:
            last_err = "auth failed for %s: %s" % (user, e)
        except Exception as e:
            last_err = "%s: %s" % (user, e)
    raise SystemExit("connect failed: %s" % last_err)


def main():
    args = sys.argv[1:]
    sudo = False
    while args and args[0] in ("--sudo", "-s"):
        sudo = True
        args.pop(0)
    cmd = " ".join(args)
    if sudo:
        cmd = "sudo -n bash -c %s" % ("'" + cmd.replace("'", "'\\''") + "'")
    c, user = try_connect()
    stdin, stdout, stderr = c.exec_command(cmd, timeout=600)
    out = stdout.read().decode("utf-8", "replace")
    err = stderr.read().decode("utf-8", "replace")
    rc = stdout.channel.recv_exit_status()
    sys.stdout.write("[login as %s]\n" % user)
    sys.stdout.write(out)
    if err.strip():
        sys.stdout.write("\n--- STDERR ---\n" + err)
    sys.stdout.write("\n--- RC=%d ---\n" % rc)
    c.close()


if __name__ == "__main__":
    main()

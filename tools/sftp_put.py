#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Upload a local file to the NAS over SFTP."""
import sys
import paramiko

HOST = "192.168.0.105"
USER = "moyu"
PWD = "moyu.nas2003"


def main():
    local, remote = sys.argv[1], sys.argv[2]
    c = paramiko.SSHClient()
    c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    c.connect(HOST, port=22, username=USER, password=PWD, timeout=15,
              allow_agent=False, look_for_keys=False)
    sftp = c.open_sftp()
    sftp.put(local, remote)
    st = sftp.stat(remote)
    print("uploaded %s -> %s (%d bytes)" % (local, remote, st.st_size))
    sftp.close()
    c.close()


if __name__ == "__main__":
    main()

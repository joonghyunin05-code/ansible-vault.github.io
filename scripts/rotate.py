#!/usr/bin/env python3
"""Only edit an existing, private, Ansible-managed temporary document."""
import os
import secrets
import stat
import sys
import yaml

def rotate(data, who):
    if who in ("vlstudent01", "vlstudent02", "vlstudent03"):
        account = data["vault_linux"][who]
        account["password"] = secrets.token_hex(16)
        account["salt"] = secrets.token_hex(8)
    else:
        key = {"vlapp": "vault_db_app_password", "vlreader": "vault_db_read_password"}[who]
        if key not in data:
            raise ValueError
        data[key] = secrets.token_hex(24)

if __name__ == "__main__":
    try:
        with os.fdopen(os.open(sys.argv[1], os.O_RDWR | os.O_NOFOLLOW), "r+") as tmp:
            s = os.fstat(tmp.fileno())
            if not (stat.S_ISREG(s.st_mode) and s.st_uid == os.getuid()
                    and s.st_nlink == 1 and (s.st_mode & 0o077) == 0):
                raise ValueError
            data = yaml.safe_load(tmp)
            rotate(data, os.environ["VAULT_LAB_ROTATE"])
            payload = yaml.safe_dump(data, sort_keys=False, default_style='"')
            tmp.seek(0)
            tmp.write(payload)
            tmp.truncate()
    except Exception:
        sys.exit("변경을 취소합니다. 파일 권한과 변수 구조를 확인하세요.")

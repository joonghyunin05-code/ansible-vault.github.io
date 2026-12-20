#!/usr/bin/env python3
"""Use only as the one-shot EDITOR of ansible-vault create. No secrets on stdout."""
import os
import secrets
import stat
import sys
import yaml

def new_values():
    return {
        "vault_linux": {
            name: {"password": secrets.token_hex(16), "salt": secrets.token_hex(8)}
            for name in ("vlstudent01", "vlstudent02", "vlstudent03")
        },
        "vault_db_app_password": secrets.token_hex(24),
        "vault_db_read_password": secrets.token_hex(24),
    }

if __name__ == "__main__":
    if len(sys.argv) != 2 or os.getenv("VAULT_LAB_CREATE") != "yes":
        sys.exit("bash scripts/init-vault.sh 명령을 사용하세요.")
    with os.fdopen(os.open(sys.argv[1], os.O_WRONLY | os.O_NOFOLLOW), "w") as tmp:
        s = os.fstat(tmp.fileno())
        if not (stat.S_ISREG(s.st_mode) and s.st_uid == os.getuid()
                and not s.st_size and s.st_nlink == 1 and (s.st_mode & 0o077) == 0):
            sys.exit("안전한 새 편집 파일만 허용합니다.")
        yaml.safe_dump(new_values(), tmp, sort_keys=False, default_style='"')

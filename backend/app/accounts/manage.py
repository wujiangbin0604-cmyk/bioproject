"""Offline migration and consistent SQLite backups, independent of app startup."""
import argparse
from pathlib import Path
import os
import sqlite3
from .db import Database


def backup_existing(source, destination):
    source,destination=Path(source),Path(destination)
    if not source.is_file():
        return False
    if destination.exists():
        raise FileExistsError('备份文件已存在，拒绝覆盖')
    destination.parent.mkdir(parents=True,exist_ok=True)
    src=sqlite3.connect(source.resolve().as_uri()+'?mode=ro',uri=True,timeout=30)
    dst=sqlite3.connect(destination)
    try:
        src.backup(dst)
        if dst.execute('PRAGMA integrity_check').fetchone()[0]!='ok':
            raise RuntimeError('数据库备份完整性检查失败')
    finally:
        src.close();dst.close()
    if os.name=='posix':os.chmod(destination,0o600)
    return True


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--db',type=Path,required=True)
    p.add_argument('--backup',type=Path,required=True,help='Existing DB is backed up BEFORE migration; never overwritten')
    args=p.parse_args()
    backed_up=backup_existing(args.db,args.backup)
    Database(args.db)
    print('Account migration OK; existing database backed up' if backed_up else 'Account migration OK; new database created')


if __name__=='__main__':main()

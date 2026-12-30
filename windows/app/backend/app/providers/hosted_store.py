"""Encrypted per-token files for the single-user hosted journal.
The Fernet key is supplied separately via a mounted Docker secret.
File names are hashed, directories are private, writes are atomic.
"""
import hashlib
import os
import tempfile
from pathlib import Path
from cryptography.fernet import Fernet
from .. import config

class HostedStore:
    def __init__(self):
        key_path=Path(os.environ.get("FXJ_CREDENTIAL_KEY_FILE","/run/secrets/credential_key"))
        self.cipher=Fernet(key_path.read_bytes().strip())
        self.root=config.data_dir()/"provider-vault"
        self.root.mkdir(mode=0o700,exist_ok=True)
        if self.root.is_symlink(): raise RuntimeError("Credential vault must not be a symlink")
        self.root.chmod(0o700)
    def available(self): return True
    def path(self,name): return self.root/hashlib.sha256(name.encode()).hexdigest()
    def get(self,name):
        try: return self.cipher.decrypt(self.path(name).read_bytes()).decode()
        except FileNotFoundError: return None
    def set(self,name,value):
        fd,tmp=tempfile.mkstemp(dir=self.root)
        try:
            with os.fdopen(fd,"wb") as f:
                f.write(self.cipher.encrypt(value.encode())); f.flush(); os.fsync(f.fileno())
            os.replace(tmp,self.path(name))
        finally:
            if os.path.exists(tmp): os.unlink(tmp)
    def delete(self,name):
        self.path(name).unlink(missing_ok=True)

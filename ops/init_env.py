"""Generate database-only credentials in a fresh, local .env."""
from pathlib import Path
import secrets,os
root=Path(__file__).resolve().parents[1]
text=(root/'.env.example').read_text(encoding='utf-8')
for key in ['MYSQL_PASSWORD','MYSQL_ROOT_PASSWORD']:
    text=text.replace(key+'=\n',key+'='+secrets.token_hex(24)+'\n')
try:
    fd=os.open(root/'.env',os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
except FileExistsError:raise SystemExit('.env already exists. Kept unchanged.')
with os.fdopen(fd,'w',encoding='utf-8') as f:f.write(text)
print('Local .env created. AI_PROVIDER=fixture')

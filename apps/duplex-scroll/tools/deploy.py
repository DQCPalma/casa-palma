# Publica a visita na Cloudflare (Worker + ficheiros estáticos), protegida por palavra-passe
# (deploy/worker.js). Copia só o que a página usa (sem tools/ nem README) para uma pasta
# temporária nova e corre o wrangler aí, com a configuração explícita de deploy/wrangler.jsonc.
#   python tools/deploy.py                       publicar (requer `npx wrangler login`)
#   python tools/deploy.py secret SITE_PASSWORD  definir um segredo (lê o valor do stdin)
import os
import shutil
import subprocess
import sys
import tempfile

app = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
stage = tempfile.mkdtemp(prefix='casa-palma-deploy-')
for name in ['worker.js', 'wrangler.jsonc']:
    shutil.copy2(os.path.join(app, 'deploy', name), stage)
if sys.argv[1:2] == ['secret']:
    args = ['secret', 'put', sys.argv[2]]
else:
    site = os.path.join(stage, 'site')
    os.makedirs(site)
    for name in ['index.html', 'styles.css']:
        shutil.copy2(os.path.join(app, name), site)
    for name in ['src', 'vendor', 'assets']:
        shutil.copytree(os.path.join(app, name), os.path.join(site, name))
    args = ['deploy']
code = subprocess.call(['npx', '--yes', 'wrangler', *args, '--config', 'wrangler.jsonc'], cwd=stage, shell=os.name == 'nt')
shutil.rmtree(stage, ignore_errors=True)
sys.exit(code)

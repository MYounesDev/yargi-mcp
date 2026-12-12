#!/usr/bin/env bash
# yargi-mcp'yi güncelle: fork'tan son kodu çek → image'ı yeniden build et → container'ı yenile.
# Yalnız /opt/yargi-mcp yığınına dokunur (Nocta, 9router, edge etkilenmez).
# Kullanım (sunucuda): bash /opt/yargi-mcp/update.sh
set -euo pipefail
cd /opt/yargi-mcp

git -C src fetch --depth 1 origin yerel
git -C src reset --hard origin/yerel

# deploy/ altındaki güncel dosyaları al (.env hariç — sır sunucuda kalır)
if [ -d src/deploy ]; then
  install -m 644 src/deploy/docker-compose.yml docker-compose.yml
  install -m 644 src/deploy/auth_app.py auth_app.py
  install -m 755 src/deploy/update.sh update.sh
fi

docker compose build
docker compose up -d

# sağlık: container içinden (curl imajda yok)
sleep 8
docker exec yargi-mcp python -c "import urllib.request; r=urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=8); print('health', r.status)"

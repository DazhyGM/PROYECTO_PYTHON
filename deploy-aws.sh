#!/usr/bin/env bash
set -e

echo "=== 1. Instalando Docker y Docker Compose en Ubuntu (AWS EC2) ==="
if ! command -v docker &> /dev/null; then
    sudo apt-get update -y
    sudo apt-get install -y docker.io docker-compose-v2 git
    sudo systemctl enable --now docker
fi

echo "=== 2. Construyendo y levantando contenedores (Django :8000 + Node.js IA :3001) ==="
sudo docker compose up -d --build

PUBLIC_IP=$(curl -s --max-time 3 http://169.254.169.254/latest/meta-data/public-ipv4 || echo "localhost")
echo ""
echo "================================================================"
echo " Despliegue completado exitosamente en AWS"
echo " -> Aplicacion Django:  http://${PUBLIC_IP}:8000/cuentas/"
echo " -> Asesor IA:          http://${PUBLIC_IP}:8000/cuentas/ia/"
echo " -> Swagger OpenAPI:    http://${PUBLIC_IP}:3001/api-docs"
echo "================================================================"

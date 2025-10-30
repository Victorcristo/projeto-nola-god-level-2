#!/bin/bash
# Backup do banco PostgreSQL do projeto Nola God Level 2

DATA=$(date +"%Y-%m-%d_%H-%M-%S")
BACKUP_FILE="backup_nola_db_$DATA.sql"

docker exec nola_db pg_dump -U nola_user nola_db > "./database/$BACKUP_FILE"

echo "Backup realizado em ./database/$BACKUP_FILE"

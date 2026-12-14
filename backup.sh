#!/bin/bash
set -e

# Добавляем папку PostgreSQL в PATH для Git Bash и WSL
if [ -d "/c/Program Files/PostgreSQL/17/bin" ]; then
    export PATH="/c/Program Files/PostgreSQL/17/bin:$PATH"
elif [ -d "/mnt/c/Program Files/PostgreSQL/17/bin" ]; then
    export PATH="/mnt/c/Program Files/PostgreSQL/17/bin:$PATH"
fi

# Выбираем имя команды (Linux vs Windows)
if command -v pg_dump &> /dev/null; then
    PG_DUMP="pg_dump"
elif command -v pg_dump.exe &> /dev/null; then
    PG_DUMP="pg_dump.exe"
else
    echo "Утилита pg_dump не найдена"
    exit 1
fi

DATE=$(date +%Y-%m-%d_%H-%M-%S)
BACKUP_DIR="./backups"
mkdir -p "$BACKUP_DIR"

export PGPASSWORD="1472"
export WSLENV="PGPASSWORD:PATH/l"

# Бэкап БД с очисткой
"$PG_DUMP" -U postgres -h localhost -p 5432 --clean --if-exists -d SportShop -f "$BACKUP_DIR/db_backup_$DATE.sql"

# Бэкап медиа-файлов
tar -czf "$BACKUP_DIR/media_backup_$DATE.tar.gz" ./media

unset PGPASSWORD
unset WSLENV

echo "Резервная копия создана:"
echo " - База: $BACKUP_DIR/db_backup_$DATE.sql"
echo " - Медиа: $BACKUP_DIR/media_backup_$DATE.tar.gz"

find "$BACKUP_DIR" -type f -mtime +7 -delete
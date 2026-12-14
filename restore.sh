#!/bin/bash
set -e

DB_BACKUP=$1
MEDIA_BACKUP=$2

# Проверка, что переданы оба аргумента и файлы существуют
if [ -z "$DB_BACKUP" ] || [ -z "$MEDIA_BACKUP" ]; then
    echo "Использование: bash restore.sh <путь_к_sql> <путь_к_tar.gz>"
    exit 1
fi

if [ ! -f "$DB_BACKUP" ] || [ ! -f "$MEDIA_BACKUP" ]; then
    echo "Один из файлов резервной копии не найден"
    exit 1
fi

# Добавляем папку PostgreSQL в PATH для Git Bash и WSL
if [ -d "/c/Program Files/PostgreSQL/17/bin" ]; then
    export PATH="/c/Program Files/PostgreSQL/17/bin:$PATH"
elif [ -d "/mnt/c/Program Files/PostgreSQL/17/bin" ]; then
    export PATH="/mnt/c/Program Files/PostgreSQL/17/bin:$PATH"
fi

# Выбираем имя команды (Linux vs Windows)
if command -v psql &> /dev/null; then
    PSQL="psql"
elif command -v psql.exe &> /dev/null; then
    PSQL="psql.exe"
else
    echo "Утилита psql не найдена"
    exit 1
fi

export PGPASSWORD="1472"
export WSLENV="PGPASSWORD:PATH/l"

echo "Очистка и восстановление базы данных SportShop"

export PGOPTIONS="-c client_min_messages=warning"
"$PSQL" -q -U postgres -h localhost -p 5432 -d SportShop -v ON_ERROR_STOP=1 -c "DROP SCHEMA public CASCADE; CREATE SCHEMA public;" > /dev/null
"$PSQL" -q -U postgres -h localhost -p 5432 -d SportShop -v ON_ERROR_STOP=1 -f "$DB_BACKUP" > /dev/null

echo "Восстановление медиа-файлов"
rm -rf ./media
tar -xzf "$MEDIA_BACKUP" -C .

unset PGPASSWORD
unset PGOPTIONS
unset WSLENV

echo "Восстановление базы данных и медиафайлов полностью завершено."


# Команда для восстановления bash restore.sh ./backups/db_backup_2026-12-13_21-15-05.sql ./backups/media_backup_2026-12-13_21-15-05.tar.gz
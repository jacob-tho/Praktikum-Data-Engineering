#!/bin/bash
# Activates venv and runs the script with logging and timestamps

cd /home/thorwaja/Coding/Praktikum_Data_Engineering

# Aktuelles Datum fürs Logfile
DATE=$(date +%d%m)
LOGFILE="logs/cron$DATE.log"
mkdir -p logs

log() {
    echo "$(date '+%F %T') - $*"
}

{
    log "Starting ETL job"

    delay=$(( RANDOM % 3600 ))
    log "Having a $delay seconds delay, to not get banned from musicbrainz"
    sleep $delay

    log "Activating virtual environment"
    source project/bin/activate

    mkdir -p profile
    log "Running cProfile on main.py..."
    python3 -m cProfile -o profile/program$DATE.prof main.py

    log "ETL job done"
} >> "$LOGFILE" 2>&1


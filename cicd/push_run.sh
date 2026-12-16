#!/bin/bash

NO_FORMAT="\033[0m"
C_LIME="\033[38;5;10m"
C_RED="\033[38;5;9m"
C_YELLOW="\033[38;5;11m"

set -e

echo -e "${C_LIME}Running push script...${NO_FORMAT}"

# Check if the environment variables are set
if [ -z "$MINIFIN_SSH_TARGET" ]; then
    echo "MINIFIN_SSH_TARGET is not set. Exiting."
    echo "set with 'export MINIFIN_SSH_TARGET=\"user@host\"' before running this script."
    exit 1
fi

# Must run from the cicd directory
if [ "$(basename "$PWD")" != "cicd" ]; then
    echo "This script must be run from the cicd directory. Exiting."
    exit 1
fi

echo "Environment variables are set. Proceeding with push..."

# Execute the push command
rsync -avz ../src/ --exclude-from="rsync-exclude.txt" "$MINIFIN_SSH_TARGET:/home/alan/Git/minifin/src"
rsync -avz ../fiddlings/ --exclude-from="rsync-exclude.txt" "$MINIFIN_SSH_TARGET:/home/alan/Git/minifin/fiddlings"

echo "******************************************************************"
echo -e "${C_LIME}Start the program remotely... ${NO_FORMAT}${C_RED}(Ctrl-C to kill)${NO_FORMAT}"

# Run the program remotely (-t to keep the interractive shell opened so you can Ctrl-C the program)

# if no parameter run default python program or run the parameter
if [ -z "$1" ]; then
    ssh -t "$MINIFIN_SSH_TARGET" "cd /home/alan/Git/minifin/src && ../bin/python minifin.py"
else
    ssh -t "$MINIFIN_SSH_TARGET" "cd /home/alan/Git/minifin/src && ../bin/python $1"
fi
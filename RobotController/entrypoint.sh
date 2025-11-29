#!/bin/bash
# /entrypoint.sh
# Start SSH in background
sudo /usr/sbin/sshd &

# Execute the original startup script with all arguments
/dockerstartup/startup.sh "$@"

# Server Disk Full

## Warning levels
Monitoring sends a warning when a disk reaches 80 percent full and a critical alert at 90 percent. A full disk can stop applications from writing logs and can crash the database.

## Finding large files
Log in to the server and list the largest folders. The usual causes are old log files, temporary files, and database backups stored on the same disk.

## Safe cleanup
Old application logs older than 30 days can be deleted. Temporary files older than 7 days can be deleted. Never delete database files or backup files without asking the database team first.

## Escalation
If cleanup does not bring usage below 80 percent, escalate to the infrastructure team to add more disk space. Include the server name, current usage, and what was already cleaned.

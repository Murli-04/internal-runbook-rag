# Database Backup and Restore

## Backup schedule
A full database backup runs every night at 02:00. Transaction log backups run every 15 minutes during working hours. Backups are kept for 30 days.

## Checking a backup
Open the backup dashboard and confirm the last nightly backup shows status Success and a file size close to the previous day. A backup that is much smaller than usual usually means it failed halfway.

## Restoring data
Restores are done only by the database team. To request a restore, create a ticket with the database name, the date and time to restore to, and the reason. Restoring to a point in time is possible up to 7 days back; older than that, only the nightly backup can be used.

## Testing restores
Once a month the database team restores the latest backup to a test server and runs the row-count check. The result is written in the monthly operations report.

# Backup policy

We back up the main database every night at 02:00 to an encrypted external disk.
Backups are kept for 30 days and then deleted automatically.

## Restore test

Once a month, one person restores the latest backup to a spare machine and checks that the app starts.

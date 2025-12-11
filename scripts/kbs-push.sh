#!/usr/bin/env bash
set -euo pipefail

# Korvengo Backup System (KBS) push helper
# - Backups $HOME/google/antigravity/workspaces
# - Uses RESTIC_REPOSITORY (SFTP target) and RESTIC_PASSWORD
# - Performs a safety dry-run by default; pass --run to perform the real backup

: ${RESTIC_REPOSITORY:="sftp:user@backup.local:/srv/restic/korvengo"}
: ${RESTIC_PASSWORD_FILE:="${HOME}/.config/korvengo/restic-password"}

WORKSPACE_PATH="${HOME}/google/antigravity/workspaces"
DRY_RUN=true

for arg in "$@"; do
  case "$arg" in
    --run) DRY_RUN=false ;; 
    --repo=*) RESTIC_REPOSITORY="${arg#--repo=}" ;;
    --pwd-file=*) RESTIC_PASSWORD_FILE="${arg#--pwd-file=}" ;;
  esac
done

if [ ! -d "$WORKSPACE_PATH" ]; then
  echo "ERROR: workspace path not found: $WORKSPACE_PATH"
  exit 2
fi

if [ ! -s "$RESTIC_PASSWORD_FILE" ]; then
  echo "ERROR: RESTIC password file missing or empty: $RESTIC_PASSWORD_FILE"
  exit 3
fi

export RESTIC_REPOSITORY
export RESTIC_PASSWORD_FILE

echo "KBS: Restic repository=$RESTIC_REPOSITORY"

echo "Running restic init check (safe)"
if ! restic snapshots >/dev/null 2>&1; then
  echo "Repository not initialized or unreachable. Run 'restic init' manually if needed."
fi

if [ "$DRY_RUN" = true ]; then
  echo "DRY-RUN: Listing files that would be backed up from $WORKSPACE_PATH"
  restic -r "$RESTIC_REPOSITORY" --password-file "$RESTIC_PASSWORD_FILE" backup --dry-run "$WORKSPACE_PATH"
  echo "To perform the real backup, re-run with --run"
  exit 0
fi

echo "Performing restic backup of $WORKSPACE_PATH"
restic -r "$RESTIC_REPOSITORY" --password-file "$RESTIC_PASSWORD_FILE" backup "$WORKSPACE_PATH"

echo "Creating restic forget + prune policy (keep 7 daily, 4 weekly, 12 monthly)"
restic -r "$RESTIC_REPOSITORY" --password-file "$RESTIC_PASSWORD_FILE" forget --keep-daily 7 --keep-weekly 4 --keep-monthly 12 --prune

echo "KBS: backup complete"

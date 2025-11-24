# AWS Cognito Backup & Restore

AWS Cognito **does not provide native snapshot or disaster recovery support** (as of March 20, 2023), so this project implements a simple, automated **backup & restore mechanism** for Cognito User Pools.

The solution:

- **Backs up** all users (and optionally groups) from a Cognito User Pool to an **S3 bucket** on a fixed schedule.
- **Restores** the User Pool on demand from the **latest backup** stored in S3.
- Uses **S3 versioning + lifecycle policies** to keep backups for up to **30 days** and then automatically delete older ones.

---

## Features

### Backup

- Runs **daily at midnight** (configurable via EventBridge rule).
- Backs up:
  - All **users** in a given Cognito User Pool.
  - All **groups** in that User Pool (if configured).
- Writes backup files to an **S3 bucket** in the same AWS account/region.
- Maintains:
  - Per-run backup files (e.g. `users-YYYYMMDDHHMM.csv`, `groups-YYYYMMDDHHMM.csv`).
  - Two **pointer files** (e.g. `latest-users` and `latest-groups`) that store the names of the latest backup files for quick lookup.

### Restore

- Restore is **manual / on demand** (e.g. invoked via Lambda, CLI, or Console).
- Uses the **latest backup** file(s) from S3 (resolved via the pointer files).
- Recreates users (and groups if configured) back into the target User Pool.

> **Note:** Backup and restore are designed to run in the **same AWS region** and typically the same AWS account.

---

## Architecture Overview

High-level components:

- **Lambda – Backup**
  - Triggered by an **EventBridge** scheduled rule (e.g. every day at `00:00`).
  - Uses the Cognito SDK to list users and groups.
  - Generates CSV files and uploads them to S3.
  - Updates the "latest" pointer objects.

- **Lambda – Restore**
  - Invoked manually (e.g. via test event, CLI, or API).
  - Reads the "latest" backup filenames from S3.
  - Downloads the matching files and imports users (and groups) into Cognito.

- **S3 Bucket**
  - **Versioning enabled.**
  - Lifecycle rule:
    - Keeps versions / backup files for **30 days**.
    - Automatically deletes older versions and backup files after 30 days.

![Cognito backup and restore](./images/aws_cognito_backup_and_restore.png)

---

## S3 Bucket Lifecycle & Versioning

The S3 bucket used for backups is configured with:

- **Versioning:**
  - Every backup upload is stored as a versioned object.
  - This allows you to roll back to previous backup files if needed (within the retention window).

- **Lifecycle Policy:**
  - Retain backup objects for **30 days**.
  - After 30 days, older versions / objects are automatically deleted by S3.
  - This keeps storage costs predictable while preserving recent history.

Recommended layout (example):

```text
s3://<BUCKET_NAME>/
  USERS/
    users-2025-01-01-000000.csv
    users-2025-01-02-000000.csv
    ...
    latest-users       # contains the file name of the latest users CSV
  GROUPS/
    groups-2025-01-01-000000.csv
    groups-2025-01-02-000000.csv
    ...
    latest-groups      # contains the file name of the latest groups CSV

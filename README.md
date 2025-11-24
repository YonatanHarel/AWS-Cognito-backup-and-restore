#AWS Cognito Backup & Restore 

#### AWS Cognito doesn't support disaster recovery (updated to March 20th, 2023). </b>Therefore we had to create this AWS Cognito (user pool backup and restore). This tool backup the desired user pool (users and groups) on fixed scheduled time using EventBridge event and store the backup file in S3 bucket. 

#### Requirements

##### General
- Backup and restore will be done on the same region ONLY.

##### Backup
- Backup will be done every day on fixed hour (total number of backup files will not be greater than 30 files per section - users and groups).
- In S3, backup files will have retention time of 30 days (this is the minimum of S3 Standard retention time)<sup>1</sup>.
- In addition to users and groups backup files we are maintaining 2 'latest' files which holds the latest backup file names (sort of pointer for better performance fetching the latest backup files).

##### Restore
- Restore process will be done on demand.
- Restore will be done using the <b>latest</b> backup file.

<sup>1</sup> retention time or versioning?

![cognito backup and restore](./images/aws_cognito_backup_and_restore.png)


### FAQ

#### Lambda Layer
As per the docs, for Python runtimes, the Lambda layer should only have 1 subfolder called python so that the Lambda can access the layer content without the need to specify the path (or it needs to be a site package within python/lib/python3.9/site-packages).

You have 2 subfolders - layer and then python.

Change your file structure to have your custom_module inside the python folder only.

```
layer.zip
|
+--- python
     |
     +--- custom_module
          |
          +--- __init__.py (contains the test() method)
```
Imported users are set to 'Email verified' BUT 'Reset Required' for password.
![imported_users.png](./images/imported_users.png)

Import Job add multiple users as a batch.
![import_users_job.png](./images/import_users_job.png)
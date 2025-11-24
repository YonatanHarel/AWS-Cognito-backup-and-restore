import logging
import os
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

if __name__ == '__main__':
    # local = True
    AWS_REGION = os.environ['AWS_REGION']
    COGNITO_USER_POOL_ID = os.environ['COGNITO_USER_POOL_ID']  # userPoolID in Users sandbox (sandbox040)
    AWS_PROFILE = os.environ['AWS_PROFILE']
    # BACKUP_FILE_USERS = os.environ['BACKUP_FILE_USERS']
    # BACKUP_FILE_GROUPS = os.environ['BACKUP_FILE_GROUPS']
    # BACKUP_BUCKET = os.environ['BACKUP_BUCKET']

    # s3 = S3(profile=AWS_PROFILE, region=AWS_REGION)

    # # DOWNLOAD GROUPS
    # s3.download_file(BACKUP_FILE_GROUPS, BACKUP_FILE_GROUPS)

    # # IMPORT GROUPS
    # csvGroups = CSV(BACKUP_FILE_GROUPS)
    # groups = csvGroups.readBackup()
    # GATTRIBUTES = [
    #     'GroupName',
    #     'Description',
    #     'Precedence'
    # ]
    # cognito = Cognito(COGNITO_ID, REGION, GATTRIBUTES)
    # cognito.importGroups(groups)

    # DOWNLOAD USERS
    # cognitS3.downloadFile(BACKUP_FILE_USERS, "/tmp/" + BACKUP_FILE_USERS)

    # csvUsers = CSV("/tmp/"+BACKUP_FILE_USERS)
    # users = csvUsers.readBackup()
    # ATTRIBUTES = [
    #     'email',
    #     'given_name',
    #     'family_name'
    # ]
    # cognitoUsers = Cognito(userPoolId=COGNITO_USER_POOL_ID, region=AWS_REGION, attributes=[], profile=AWS_PROFILE)
    # cognitoUsers.import_users()

    # IMPORT USERS

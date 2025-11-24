import logging
import os
import random
import string
import traceback

from dotenv import load_dotenv

from shared_utils import Cognito
from shared_utils import S3
from shared_utils.csv.csv import CSV
from shared_utils.log.log_utils import configure_logger

load_dotenv()
configure_logger(service="test_cognito_user_pool")
logger = logging.getLogger(__name__)


def generate_user():
    letters = string.ascii_letters
    digits = string.digits

    valid_chars = letters + digits
    login_len = random.randint(4, 15)
    login = ''
    for i in range(login_len):
        pos = random.randint(0, len(valid_chars) - 1)
        login = login + valid_chars[pos]
    if login[0].isnumeric():
        pos = random.randint(0, len(valid_chars) - 10)
        login = valid_chars[pos] + login
    servers = ['@gmail', '@yahoo', '@redmail', '@hotmail', '@bing']
    servpos = random.randint(0, len(servers) - 1)
    email = login + servers[servpos]
    tlds = ['.com', '.in', '.gov', '.ac.in', '.net', '.org']
    tldpos = random.randint(0, len(tlds) - 1)
    email = email + tlds[tldpos]
    return email


def password_generator():
    special_chars = string.punctuation

    pwlist = ([random.choice(special_chars),
               random.choice(string.digits),
               random.choice(string.ascii_letters),
               random.choice(string.ascii_lowercase),
               random.choice(string.ascii_uppercase),
               ]
              + [random.choice(string.ascii_lowercase
                               + string.ascii_uppercase
                               + string.digits
                               + special_chars
                               + string.ascii_letters) for i in range(4)])
    random.shuffle(pwlist)
    pwd = ''.join(pwlist)
    return pwd


if __name__ == '__main__':
    AWS_REGION = os.environ['AWS_REGION']
    COGNITO_USER_POOL_ID = os.environ['COGNITO_USER_POOL_ID']  # userPoolID in Users sandbox (sandbox040)
    AWS_PROFILE = os.environ['AWS_PROFILE']
    LATEST_USERS_BACKUP_FILENAME = os.environ['LATEST_USERS_BACKUP_FILENAME']
    LATEST_GROUPS_BACKUP_FILENAME = os.environ['LATEST_GROUPS_BACKUP_FILENAME']
    BUCKET_NAME = os.environ['BUCKET_NAME']
    COGNITO_USER_CLIENT_ID = os.environ['COGNITO_USER_CLIENT_ID']
    GATTRIBUTES = [
        'GroupName',
        'UserPoolId',
        'LastModifiedDate',
        'CreationDate'
    ]

    # usernames = [generate_user() for i in range(40)]
    # print(usernames)
    cognito_test = Cognito(COGNITO_USER_POOL_ID, AWS_REGION, [], AWS_PROFILE)
    s3_test = S3(AWS_REGION, BUCKET_NAME, AWS_PROFILE)

    try:
        # # generate users and create them in AWS cognito user pool
        # # for user in usernames:
        # #     cognito_test.create_user(user, password_generator(), COGNITO_USER_CLIENT_ID)
        #
        user_pool_attributes = cognito_test.get_attributes()
        csv_users = CSV(user_pool_attributes, "users")
        # list all users
        user_records = cognito_test.list_users()
        # save users to file
        csv_users.generate_user_content(user_records)
        users_filename = csv_users.save_to_file()
        s3_test.upload_file(users_filename, 'USERS')
        # display info
        logger.info({"message": "Total Exported User Records: " + str(csv_users.get_csv_lines_count())})

        # init groups csv class
        csv_groups = CSV(GATTRIBUTES, "groups")
        # list all groups
        group_records = cognito_test.list_groups()
        # save groups to file
        csv_groups.generate_group_content(group_records)
        groups_filename = csv_groups.save_to_file()
        s3_test.upload_file(groups_filename, 'GROUPS')
        # display info
        logger.info({"message": "Total Exported Group Records: " + str(csv_groups.get_csv_lines_count())})

        #########################
        # remove users
        #########################

        #########################
        # restore
        #########################
        # backup_filename = s3_test.get_object_content(LATEST_USERS_BACKUP_FILENAME)
        # file_path = os.path.join(os.path.dirname(__file__), backup_filename)
        # s3_test.download_file(backup_filename, backup_filename)
        # cognito_test.import_users(s3_test)
    except Exception as e:
        logger.critical({'message': 'Error creating users and backup', 'trace': traceback.format_exc()})
        print('done')
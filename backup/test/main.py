import logging
import os
from dotenv import load_dotenv

from shared_utils.cloud import Cognito
from shared_utils.csv.csv import CSV

load_dotenv()

logger = logging.getLogger(__name__)

if __name__ == '__main__':
    # local = True
    COGNITO_REGION_NAME = os.environ['COGNITO_REGION_NAME']
    COGNITO_USER_POOL_ID = os.environ['COGNITO_USER_POOL_ID']  # userPoolID in Users sandbox (sandbox040)
    AWS_PROFILE = os.environ['AWS_PROFILE']
    GATTRIBUTES = [
        'GroupName',
        'UserPoolId',
        'LastModifiedDate',
        'CreationDate'
    ]

    # INIT
    cognito = Cognito(COGNITO_USER_POOL_ID, COGNITO_REGION_NAME, [], AWS_PROFILE)
    user_pool_attributes = cognito.get_attributes()
    csv_users = CSV(user_pool_attributes, "users")

    # list all users
    user_records = cognito.list_users()
    # save users to file
    csv_users.generate_user_content(user_records)
    # csv_users.save_to_file()
    # # display info
    # logger.info({"message": "Total Exported User Records: " + str(csv_users.get_csv_lines_count())})
    #
    # # init groups csv class
    # csv_groups = CSV(GATTRIBUTES, "groups")
    # # list all groups
    # group_records = cognito.list_grouops()
    # # save groups to file
    # csv_groups.generate_group_content(group_records)
    # csv_groups.save_to_file()
    # # display info
    # logger.info({"message": "Total Exported Group Records: " + str(csv_groups.get_csv_lines_count())})

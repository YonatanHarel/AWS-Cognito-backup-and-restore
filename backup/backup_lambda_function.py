import logging
import os

from shared_utils.cloud.aws import S3, Cognito
from shared_utils.csv.csv import CSV
from shared_utils.log.log_utils import configure_logger
from shared_utils.models.event_model import create_event_input

STAGE = os.environ.get("STAGE", "local")

configure_logger(service="backup_cognito_user_pool", environment=STAGE)
logger = logging.getLogger(__name__)


def lambda_handler(event, context):
    params = create_event_input(event)

    # INIT CLASSES
    idp_client = Cognito(params.cognito_user_pool, params.aws_region, [])
    s3_client = S3(params.aws_region, params.s3_bucket_name)

    user_pool_attributes = idp_client.get_attributes()
    csv_users = CSV(user_pool_attributes, "users")
    # list all users
    user_records = idp_client.list_users()
    # save users to file
    csv_users.generate_user_content(user_records)
    users_filename = csv_users.save_to_file()
    s3_client.upload_file(users_filename, 'USERS')
    # display info
    logger.info({"message": "Total Exported User Records: " + str(csv_users.get_csv_lines_count())})

    # list all users groups
    username_list = [user['Username'] for user in user_records]
    users_groups_list = idp_client.get_list_groups_for_users(username_list)
    s3_client.upload_users_to_groups_list_to_s3(users_groups_list)

    # init groups csv class
    csv_groups = CSV(params.gAttributes, "groups")
    # list all groups
    group_records = idp_client.list_groups()
    # save groups to file
    csv_groups.generate_group_content(group_records)
    groups_filename = csv_groups.save_to_file()
    s3_client.upload_file(groups_filename, 'GROUPS')
    # display info
    logger.info({"message": "Total Exported Group Records: " + str(csv_groups.get_csv_lines_count())})
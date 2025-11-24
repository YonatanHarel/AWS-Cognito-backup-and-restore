import logging
import time

from dotenv import load_dotenv

from shared_utils.cloud.aws import S3, Cognito
from shared_utils.csv.csv import CSV
from shared_utils.log.log_utils import configure_logger
from shared_utils.models.event_model import create_event_input

configure_logger(service="restore_cognito_user_pool")
logger = logging.getLogger(__name__)


def prepare_user_attributes(user_details):
    user_attrs = []
    username = None
    for attr_key, attr_val in user_details.items():
        if 'cognito' in attr_key:
            if 'username' in attr_key and attr_val:
                username = attr_val
            continue
        attribute = {
            'Name': attr_key,
            'Value': attr_val
        }
        user_attrs.append(attribute)
        if 'email' in attr_key and username is not None:
            username = attr_val

    return username, user_attrs


def lambda_handler(event, context):
    params = create_event_input(event)

    idp_client = Cognito(params.cognito_user_pool, params.aws_region, [])
    s3_client = S3(params.aws_region, params.s3_bucket_name)
    csv_handler = CSV()

    users_latest_filename, users_list_file = s3_client.get_users_latest_file_from_s3()
    s3_client.download_backup_file(users_latest_filename, "/tmp/" + users_list_file)
    # backup_users_list_dict = csv_handler.readBackup(users_list_file)

    # create users
    import_response = idp_client.import_users("/tmp/" + users_list_file)
    job_id = import_response['UserImportJob']['JobId']
    logger.info({"message": "Monitoring user pool import users job"})
    start_time = time.time()
    while import_response['UserImportJob']['Status'] in ['Created', 'Pending', 'InProgress']:
        response = idp_client.get_import_job_status(job_id)
        if response['UserImportJob']['Status'] in ['Stopping', 'Expired', 'Stopped', 'Failed', 'Succeeded']:
            break
        logger.debug({"message": f"import job {job_id} is in status {response['UserImportJob']['Status']}. Waiting 5 secs..."})
        time.sleep(5)

    job_status = response['UserImportJob']['Status']
    job_exec_time = time.time() - start_time
    logger.info({"message": f"job {job_id} finished with status {job_status} in {job_exec_time} seconds."})
    if job_status in ['Expired', 'Failed']:
        logger.error({"message": f"job {job_id} finished with errors"})

    # get list of groups and create groups
    groups_latest_filename, group_list_file = s3_client.get_groups_latest_file_from_s3()
    s3_client.download_backup_file(groups_latest_filename, "/tmp/" + group_list_file)
    backup_groups_list_dict = csv_handler.readBackup(group_list_file)
    idp_client.create_groups(backup_groups_list_dict)

    # get list of users_in_groups
    user2groups_dict = s3_client.get_users_to_groups_latest_content_from_s3()
    idp_client.add_user_to_group(user2groups_dict)


# if __name__ == '__main__':
#     load_dotenv()
#     event = {
#         'AWS_REGION': os.environ.get('AWS_REGION', None),
#         'COGNITO_USER_POOL_ID': os.environ.get('COGNITO_USER_POOL_ID', None),
#         'COGNITO_USER_CLIENT_ID': os.environ.get('COGNITO_USER_CLIENT_ID', None),
#         'S3_BUCKET_NAME': os.environ.get('S3_BUCKET_NAME', None)
#     }
#
#     lambda_handler(event, None)

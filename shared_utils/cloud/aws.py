import io
import json
import logging
import os
import time
import traceback
from datetime import datetime

import boto3
import requests

logger = logging.getLogger(__name__)


class Cognito:
    def __init__(self, userPoolId, region, attributes=[], profile=None):
        self._idp_client = None
        self._user_pool_id = userPoolId
        self._region = region
        self._attributes = attributes
        self._credentials = None
        if profile is None:
            self._create_client()
        else:
            self._connect_to_aws_locally(profile)

    def _connect_to_aws_locally(self, profile: str) -> None:
        my_session = boto3.session.Session(profile_name=profile)
        self._credentials = my_session.get_credentials()
        self._idp_client = boto3.client('cognito-idp',
                                        aws_access_key_id=self._credentials.access_key,
                                        aws_secret_access_key=self._credentials.secret_key,
                                        aws_session_token=self._credentials.token,
                                        region_name=self._region)

    def _create_client(self):
        self._idp_client = boto3.client('cognito-idp', region_name=self._region)

    def get_attributes(self):
        try:
            headers = self._idp_client.get_csv_header(UserPoolId=self._user_pool_id)
            self._attributes = headers["CSVHeader"]
            return self._attributes
        except Exception as e:
            logger.critical({"message": "There is an error listing users attributes", "trace": traceback.format_exc()})
            exit()

    def list_users(self):
        try:
            users = []
            next_page = None
            kwargs = {
                'UserPoolId': self._user_pool_id,
            }
            users_remain = True

            while (users_remain):
                if next_page:
                    kwargs['PaginationToken'] = next_page
                response = self._idp_client.list_users(**kwargs)
                users.extend(response['Users'])
                next_page = response.get('PaginationToken', None)
                users_remain = next_page is not None
                # COOL DOWN BEFORE NEXT QUERY
                time.sleep(0.15)

            return users
        except Exception as e:
            logger.critical({"message": "There is an error listing cognito users", "trace": traceback.format_exc()})
            exit()

    def list_groups(self):
        try:
            groups = []
            next_page = None
            kwargs = {
                'UserPoolId': self._user_pool_id
            }
            groups_remain = True

            while (groups_remain):
                if next_page:
                    kwargs['NextToken'] = next_page
                response = self._idp_client.list_groups(**kwargs)
                groups.extend(response['Groups'])
                next_page = response.get('NextToken', None)
                groups_remain = next_page is not None
                # COOL DOWN BEFORE NEXT QUERY
                time.sleep(0.15)
            return groups
        except Exception as e:
            logger.critical({"message": "Error in listing Cognito groups", "trace": traceback.format_exc()})
            exit()

    def get_list_groups_for_users(self, users):
        users_groups_list = []
        for user in users:
            try:
                groups = []
                next_page = None
                kwargs = {
                    'UserPoolId': self._user_pool_id,
                    'Username': user
                }
                groups_remain = True

                while groups_remain:
                    if next_page:
                        kwargs['NextToken'] = next_page
                    response = self._idp_client.admin_list_groups_for_user(**kwargs)
                    groups = [group['GroupName'] for group in response['Groups']]
                    next_page = response.get('NextToken', None)
                    groups_remain = next_page is not None
                    # COOL DOWN BEFORE NEXT QUERY
                    time.sleep(0.15)
                for group in groups:
                    user_groups = {
                        'Username': user,
                        'GroupName': group
                    }
                    users_groups_list.append(user_groups)
            except Exception as e:
                logger.critical({"message": "Error in listing Cognito groups", "trace": traceback.format_exc()})
        return users_groups_list

    def import_users(self, users_list_filename):
        cloudwatch_logs_role_arn = os.environ['CLOUDWATCH_LOGS_ROLE_ARN']
        try:
            # backup_filename = s3_client.get_object_content(s3_client.get_latest_user_filename())
            # users_list_filename = "users_backup.csv"
            # s3_client.download_file(backup_filename, users_list_filename)  # DEBUG
            timestamp = datetime.now().strftime("%Y%m%d-%H%M")
            response = self._idp_client.create_user_import_job(
                JobName='Import-Users-' + timestamp,
                UserPoolId=self._user_pool_id,
                CloudWatchLogsRoleArn=cloudwatch_logs_role_arn
            )

            # Upload the backup file to Cognito import job
            content_deposition = 'attachment;filename=' + users_list_filename
            presigned_url = response['UserImportJob']['PreSignedUrl']
            print(presigned_url)
            headers_dict = {
                'x-amz-server-side-encryption': 'aws:kms',
                'Content-Disposition': content_deposition
            }
            with open(users_list_filename, 'rb') as csvFile:
                file_upload_response = requests.put(
                    presigned_url,
                    data=csvFile,
                    headers=headers_dict
                )

            response2 = self._idp_client.start_user_import_job(
                UserPoolId=self._user_pool_id,
                JobId=response["UserImportJob"]["JobId"]
            )
            return response2
        except Exception as e:
            logger.critical({"message": "Failed to create Cognito import job", "trace": traceback.format_exc()})
            exit()

    def create_groups(self, group_list):
        for group in group_list:
            try:
                response = self._idp_client.create_group(
                    GroupName=group['GroupName'],
                    UserPoolId=self._user_pool_id,
                    # Description=None,
                    # RoleArn=None,
                )
            except Exception as e:
                logger.error({"message": "Failed to create Cognito group %s".format(), "trace": traceback.format_exc()})

    def create_user(self, username, user_attrs):
        response = self._idp_client.admin_create_user(
            UserPoolId=self._user_pool_id,
            Username=username,
            UserAttributes=user_attrs
        )
        return response

    def add_user_to_group(self, users_groups_list):
        for user_groups in users_groups_list:
            kwargs = {
                'UserPoolId': self._user_pool_id,
                'Username': user_groups['Username'],
                'GroupName': user_groups['GroupName']
            }
            try:
                response = self._idp_client.admin_add_user_to_group(**kwargs)
            except Exception as e:
                logger.critical({"message": "Failed to add groups to user %s Cognito import job".format(user_groups['Username']), "trace": traceback.format_exc()})

    def get_import_job_status(self, job_id):
        try:
            response = self._idp_client.describe_user_import_job(
                UserPoolId=self._user_pool_id,
                JobId=job_id
            )
        except Exception as e:
            logger.critical({"message": "Failed to get import job status [job ID: %s]".format(job_id), "trace": traceback.format_exc()})
        return response

class S3:
    def __init__(self, region, bucket, profile=None):
        self._region = region
        self._bucket = bucket
        self._latest_users_filename = 'latest_users'
        self._latest_groups_filename = 'latest_groups'
        self._latest_users_groups_filename = 'latest_users_groups.json'
        self._credentials = None
        self._client_s3 = None
        if profile is None:
            self._create_client()
        else:
            self._connect_to_aws_locally(profile)

    def _connect_to_aws_locally(self, profile: str) -> None:
        my_session = boto3.session.Session(profile_name=profile)
        self._credentials = my_session.get_credentials()
        self._client_s3 = boto3.client('s3',
                                       aws_access_key_id=self._credentials.access_key,
                                       aws_secret_access_key=self._credentials.secret_key,
                                       aws_session_token=self._credentials.token,
                                       region_name=self._region)

    def _create_client(self):
        self._client_s3 = boto3.client('s3', region_name=self._region)

    def upload_file(self, file, type):
        try:
            key = os.path.basename(file)
            with open(file, 'rb') as data:
                self._client_s3.upload_fileobj(data, self._bucket, key)
            self._update_latest_file(key, type)
        except Exception as e:
            logger.critical(traceback.format_exc())
            exit()
        finally:
            os.remove(file)
            logger.info({'message': 'File \'%s\' removed successfully' % file})

    def _update_latest_file(self, backup_filename, type):
        try:
            latest_index_file = io.BytesIO(bytearray(backup_filename, 'utf-8'))
            if type == 'USERS':
                self._client_s3.upload_fileobj(latest_index_file, self._bucket, self._latest_users_filename)
            elif type == 'GROUPS':
                self._client_s3.upload_fileobj(latest_index_file, self._bucket, self._latest_groups_filename)
        except Exception as e:
            logger.critical(
                {'message': 'Failed to update %s latest file'.format(type), 'trace': traceback.format_exc()})

    def get_object_content(self, key):
        try:
            backup_obj = self._client_s3.get_object(
                Bucket=self._bucket,
                Key=key
            )["Body"].read().decode('utf-8')
            return backup_obj
        except Exception as e:
            logger.critical({"message": "Error getting content file from S3.\nPath: %s".format(key),
                             "trace": traceback.format_exc})
            return None

    def download_file(self, key, filename):
        try:
            self._client_s3.download_file(self._bucket, key, filename)
        except Exception as e:
            logger.critical({"message": "Failed to download users backup file - %s".format(key)})
            return None

    def get_latest_user_filename(self) -> str:
        return self._latest_users_filename

    def get_latest_groups_filename(self) -> str:
        self._latest_groups_filename

    def get_latest_users_to_groups_filename(self) -> str:
        self._latest_users_groups_filename

    def get_users_latest_file_from_s3(self):
        users_latest_filename = self.get_object_content(self._latest_users_filename)
        users_list_file = "users_backup.csv"
        return users_latest_filename, users_list_file

    def get_groups_latest_file_from_s3(self):
        groups_latest_filename = self.get_object_content(self._latest_groups_filename)
        groups_list_file = "groups_backup.csv"
        return groups_latest_filename, groups_list_file

    def get_users_to_groups_latest_content_from_s3(self):
        usergroups_content = self.get_object_content(self._latest_users_groups_filename)
        return json.loads(usergroups_content)

    def download_backup_file(self, filename, dest_filename):
        self.download_file(filename, dest_filename)

    def upload_users_to_groups_list_to_s3(self, data):
        try:
            self._client_s3.put_object(Body=json.dumps(data), Bucket=self._bucket, Key=self._latest_users_groups_filename)
        except Exception as e:
            logger.critical(
                {'message': 'Failed to update %s latest file'.format(type), 'trace': traceback.format_exc()})
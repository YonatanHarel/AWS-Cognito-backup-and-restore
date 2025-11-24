from dataclasses import dataclass, field

GATTRIBUTES = [
    'GroupName',
    'UserPoolId',
    'LastModifiedDate',
    'CreationDate'
]


class Validations:
    def __post_init__(self):
        for name, field in self.__dataclass_fields__.items():
            if method := getattr(self, f"validate", None):
                method(getattr(self, name), field=field, name=name)


@dataclass
class EventInput(Validations):
    aws_region: str
    cognito_user_pool: str
    cognito_user_client_id: str
    s3_bucket_name: str
    latest_user_backup_filename: str = 'latest_users'
    latest_groups_backup_filename: str = 'latest_groups'
    gAttributes: list = field(default_factory=lambda: ['GroupName', 'UserPoolId', 'LastModifiedDate', 'CreationDate'])

    def validate(self, value, **_) -> str:
        if value is None:
            raise ValueError(f"{_.get('name')} cannot be empty")


def create_event_input(input_dict: dict) -> EventInput:
    return EventInput(
        aws_region=input_dict.get('AWS_REGION', None),
        cognito_user_pool=input_dict.get('COGNITO_USER_POOL_ID', None),
        cognito_user_client_id=input_dict.get('COGNITO_USER_CLIENT_ID', None),
        s3_bucket_name=input_dict.get('S3_BUCKET_NAME', None)
    )

# if __name__ == '__main__':
#     event = {'payload': {
#         'AWS_REGION': 'eu-west-1',
#         'COGNITO_USER_POOL_ID': 'eu-west-1_wX2fcXitk',
#         'COGNITO_USER_CLIENT_ID': '7fkaasjcmep6aandats8km226c',
#         'S3_BUCKET_NAME': 'yh-backup-test'
#     }
#     }
#
# event_input = create_event_input(event)
# print(event_input)

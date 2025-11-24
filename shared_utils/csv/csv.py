import csv
import logging
import os.path
import traceback
from datetime import datetime

logger = logging.getLogger(__name__)


class CSV:
    # Init titles and filenames
    def __init__(self, attributes=None, prefix=None):
        self._attributes = attributes
        self._filename = datetime.now().strftime("%Y%m%d-%H%M") + \
                         "_cognito_backup_" + prefix + ".csv" if prefix else None

        self._csv_lines = []
        self._folder = "/tmp/"

    def generate_user_content(self, users):
        # TODO - if phone is empty then phoneVerified should be 'False'
        #        if mail is empty then emailVerified should be 'False'
        # DONE
        try:
            # adding titles
            csv_new_lines = self._add_titles()

            #  adding users
            for user in users:
                """ Fetch Required Attributes Provided """
                csv_line = csv_new_lines.copy()
                for req_attr in self._attributes:
                    csv_line[req_attr] = ''
                    if req_attr in user.keys():
                        csv_line[req_attr] = str(user[req_attr])
                        continue
                    for user_attr in user['Attributes']:
                        if user_attr['Name'] == req_attr:
                            csv_line[req_attr] = str(user_attr['Value'])
                        if user_attr['Name'] == 'email':
                            csv_line['phone_number_verified'] = "false"
                        if user_attr['Name'] == 'phone_number':
                            csv_line['email_verified'] = "false"
                csv_line["cognito:mfa_enabled"] = "false"
                csv_line["cognito:username"] = csv_line["email"]
                self._csv_lines.append(",".join(csv_line.values()) + '\n')
            return self._csv_lines
        except Exception as e:
            logger.critical({"message": "Error generating users content in csv", "trace": traceback.format_exc()})
            exit()

    # Generate CSV content. Every column in a row is split with ","
    # First are added the titles and then all groups are looped.
    def generate_group_content(self, groups):
        try:
            self._add_titles()

            for group in groups:
                csv_line = {}
                for group_param in self._attributes:
                    csv_line[str(group_param)] = str(group[str(group_param)])
                self._csv_lines.append(",".join(csv_line.values()) + '\n')
            return self._csv_lines
        except Exception as e:
            logger.critical({"message": "Error generating group(s) content in csv", "trace": traceback.format_exc()})
            exit()

    # Add titles to first row and make it as a template
    def _add_titles(self):
        csv_new_lines = {self._attributes[i]: '' for i in range(len(self._attributes))}
        self._csv_lines.append(",".join(csv_new_lines) + '\n')
        return csv_new_lines

    # Save generated content to a file
    def save_to_file(self):
        try:
            save_path = os.path.join(self._folder, self._filename)
            csv_file = open(save_path, 'a')
            csv_file.writelines(self._csv_lines)
            csv_file.close()
        except Exception as e:
            logger.critical({"message": "Failed to saving csv file", "trace": traceback.format_exc()})
            exit()
        return save_path

    def get_csv_lines_count(self):
        return len(self._csv_lines)

    def readBackup(self, filename, debug=False):
        file_path = os.path.join(self._folder, filename)
        with open(file_path, 'r') as csvFile:
            reader = csv.DictReader(csvFile)
            data_list_dict = list(reader)
            return data_list_dict


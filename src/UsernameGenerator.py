import os

class UsernameGenerator:
    """
    A class to generate usernames based on user records from input text files and save them to defined output file.
    """

    def __init__(self, output_file: str, input_files: list[str]):
        """
        Initializes the UsernameGenerator.

        Args:
            output_file (str): The name of the output file where generated usernames will be saved.
            input_files (list[str]): A list of input text files containing user records.
        """
        self.output_file = output_file
        self.input_files = input_files

        self.username_count = dict()
        self.processed_user_records = list()

    def run(self):
        """
        Runs the username generation process and writes the results to the output file.
        """
        self._process_input_files()

        try:
            with open(self.output_file, 'w') as output_file:
                for user_record in self.processed_user_records:
                    output_file.write(f"{user_record}\n")
            print(f"Usernames were successfully written to '{self.output_file}'")
        
        except Exception as e:
            print(f"Error writing to output file '{self.output_file}': {e}")
    
    def _process_input_files(self):
        """
        Processes all input files and generates usernames for each user record.
        """
        if self.input_files is None:
            raise ValueError("input_files cannot be None - no input to process")

        for file_path in self.input_files:
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"Input file '{file_path}' does not exist")
            
            try:
                with open(file_path, 'r') as input_file:
                    for line_num, user_record in enumerate(input_file):
                        user_record = user_record.strip()
                        if not user_record:
                            # Skip empty lines
                            continue
                        
                        user_record_array = user_record.split(":")
                        if len(user_record_array) != 5:
                            print(f"Warning: Skipping line {line_num} in file '{file_path}': Unexpected format (expected 5 fields separated by ':')")
                            continue
                        
                        try:
                            self.processed_user_records.append(":".join([
                                user_record_array[0], # User ID
                                self._generate_username(user_record), # Generated username
                                *user_record_array[1:] # Unpacked remaining fields (Forename, Middle name, Last name, Department)
                            ]))

                        except ValueError as ve:
                            print(f"Warning: Skipping line {line_num} in file '{file_path}': {ve}")
                            continue

                        except Exception as e:
                            print(f"Error processing line {line_num} in file '{file_path}': {e}")
                            continue

            except Exception as e:
                print(f"Error processing file '{file_path}': {e}")
    
    def _generate_username(self, user_record: str) -> str:
        """
        Generates a username based on the provided user record.

        Args:
            user_record (str): A string in the format "UserID:Forename:MiddleName:Surname:Department".

        Returns:
            str: Generated username.
        """
        if user_record is None:
            raise ValueError("user_record cannot be None")
    
        user_record_array = user_record.split(":")

        if len(user_record_array) != 5:
            raise ValueError("user_record wrong format - must contain exactly 5 fields separated by ':'")

        forename = user_record_array[1]
        middlename = user_record_array[2]
        surname = user_record_array[3]
        
        if len(forename) < 1 or len(surname) < 1:
            raise ValueError("First name and last name must be at least 1 character long")
        
        if not forename.isalpha() or not surname.isalpha():
            raise ValueError("First name and last name must contain only letters")

        if middlename == "":
            # Middle name is missing - use only first letter of first name and rest of last name
            user_name = f"{forename[0].lower()}{surname.lower()}"
        else:
            # Middle name is present - use first letter of first name, first letter of middle name, and rest of last name
            if not middlename.isalpha():
                raise ValueError("Middlename, if present, must contain only letters")
            user_name = f"{forename[0].lower()}{middlename[0].lower()}{surname.lower()}"

        # Ensure username is at most 8 characters long
        user_name = user_name[:8]

        # Duplicate handling
        if user_name in self.username_count.keys():
            self.username_count[user_name] += 1
            user_name = f"{user_name}{self.username_count[user_name]-1}"
        else:
            self.username_count[user_name] = 1

        return user_name
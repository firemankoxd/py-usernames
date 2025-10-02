import pytest
from src.UsernameGenerator import UsernameGenerator


@pytest.fixture
def generator():
    """Returns a UsernameGenerator instance with dummy file paths."""
    return UsernameGenerator("dummy_output_file.txt", ["dummy_input_file.txt"])


class TestUsernameGeneration:
    """
    Tests for the _generate_username function.
    """

    # Test data
    USER_RECORD_OK_WITH_MIDDLENAME = "1234:Jozef:Miloslav:Hurban:Legal"
    USER_RECORD_OK_WITHOUT_MIDDLENAME = "1234:Jozef::Hurban:Legal"
    USER_RECORD_OK_LONG_SURNAME = "1234:Jozef:Miloslav:Radivojevic:Legal"
    USER_RECORD_NOK_INVALID_FORENAME = "1234:Jozef99:Miloslav:Hurban:Legal"
    USER_RECORD_NOK_INVALID_SURNAME = "1234:Jozef:Miloslav:Hurban99:Legal"
    USER_RECORD_NOK_INVALID_MIDDLENAME = "1234:Jozef:Miloslav99:Hurban:Legal"
    USER_RECORD_NOK_MISSING_FORENAME = "1234::Miloslav:Hurban:Legal"
    USER_RECORD_NOK_MISSING_SURNAME = "1234:Jozef:Miloslav::Legal"
    USER_RECORD_NOK_INCOMPLETE = "1234:Jozef:Miloslav:Hurban"
    USER_RECORD_NOK_NONE = None

    def test_generate_with_middle_name(self, generator):
        """
        Tests _generate_username for OK record that includes a middle name.
        """
        username = generator._generate_username(self.USER_RECORD_OK_WITH_MIDDLENAME)
        assert username == "jmhurban"

    def test_generate_without_middle_name(self, generator):
        """
        Tests _generate_username for OK record that does not include a middle name.
        """
        username = generator._generate_username(self.USER_RECORD_OK_WITHOUT_MIDDLENAME)
        assert username == "jhurban"

    def test_generate_long_surname_truncation(self, generator):
        """
        Tests _generate_username for correctly generated username with long surname.
        """
        username = generator._generate_username(self.USER_RECORD_OK_LONG_SURNAME)
        assert username == "jmradivo" # Ensure truncation to 8 characters

    def test_generate_for_duplicate_usernames(self, generator):
        """
        Tests the handling of _generate_username for duplicate usernames.
        """
        username1 = generator._generate_username(self.USER_RECORD_OK_WITH_MIDDLENAME)
        username2 = generator._generate_username(self.USER_RECORD_OK_WITH_MIDDLENAME)
        username3 = generator._generate_username(self.USER_RECORD_OK_WITH_MIDDLENAME)

        assert username1 == "jmhurban"
        assert username2 == "jmhurban1"
        assert username3 == "jmhurban2"

    def test_generate_invalid_forename_raises_error(self, generator):
        """
        Tests that _generate_username raises a ValueError for a forename with non-alphabetic characters.
        """
        with pytest.raises(ValueError, match="First name and last name must contain only letters"):
            generator._generate_username(self.USER_RECORD_NOK_INVALID_FORENAME)

    def test_generate_invalid_surname_raises_error(self, generator):
        """
        Tests that _generate_username raises a ValueError for a surname with non-alphabetic characters.
        """
        with pytest.raises(ValueError, match="First name and last name must contain only letters"):
            generator._generate_username(self.USER_RECORD_NOK_INVALID_SURNAME)

    def test_generate_invalid_middlename_raises_error(self, generator):
        """
        Tests that _generate_username raises a ValueError for a middlename with non-alphabetic characters.
        """
        with pytest.raises(ValueError, match="Middlename, if present, must contain only letters"):
            generator._generate_username(self.USER_RECORD_NOK_INVALID_MIDDLENAME)

    def test_generate_missing_forename_raises_error(self, generator):
        """
        Tests that _generate_username raises a ValueError for a missing forename.
        """
        with pytest.raises(ValueError, match="First name and last name must be at least 1 character long"):
            generator._generate_username(self.USER_RECORD_NOK_MISSING_FORENAME)

    def test_generate_missing_surname_raises_error(self, generator):
        """
        Tests that _generate_username raises a ValueError for a missing surname.
        """
        with pytest.raises(ValueError, match="First name and last name must be at least 1 character long"):
            generator._generate_username(self.USER_RECORD_NOK_MISSING_SURNAME)

    def test_generate_incomplete_user_record_raises_error(self, generator):
        """
        Tests that _generate_username raises a ValueError when the user record is incomplete.
        """
        with pytest.raises(ValueError):
            generator._generate_username(self.USER_RECORD_NOK_INCOMPLETE)

    def test_generate_none_user_record_raises_error(self, generator):
        """
        Tests that _generate_username raises a ValueError when None is passed as the record.
        """
        with pytest.raises(ValueError, match="user_record cannot be None"):
            generator._generate_username(self.USER_RECORD_NOK_NONE)


class TestInputFileProcessing:
    """
    Tests for the _process_input_files function.
    """

    # Test data
    INPUT_FILES_NOK_NONE = None
    INPUT_FILES_NOK_NOT_FOUND = ["non_existent_file.txt"]
    USER_RECORD_OK = "1234:Jozef:Miloslav:Hurban:Legal"
    USER_RECORD_NOK = "1234:Jozef:Miloslav:Hurban" # Missing Department field
    USER_RECORD_EMPTY = ""
    USER_RECORD_COMBINED = "\nNot a valid line\n1234:Jozef:Miloslav:Hurban:Legal\n2345:Jozef::Hurban:Legal\n9999:Miloslav:Hurban:Legal\n"

    def test_process_input_files_stores_valid_records(self, generator, tmp_path):
        """
        Tests that _process_input_files correctly processes and stores valid user records.
        """
        input_file = tmp_path / "input.txt"
        input_file.write_text(f"{self.USER_RECORD_COMBINED}\n") # Contains 2 valid and 3 invalid lines
        generator.input_files = [str(input_file)]

        # Mock the _generate_username method to avoid dependency on its logic
        def mock_generate_username(*args, **kwargs):
            return "mocked_username"
        generator._generate_username = mock_generate_username

        generator._process_input_files()

        assert len(generator.processed_user_records) == 2
        # Check if specific IDs (of correct lines) are present
        assert "1234" in generator.processed_user_records[0]
        assert "2345" in generator.processed_user_records[1]

    def test_process_input_files_raises_error_on_none_input(self, generator):
        """
        Tests that _process_input_files raises a ValueError when input_files is None.
        """
        generator.input_files = self.INPUT_FILES_NOK_NONE
        with pytest.raises(ValueError, match="input_files cannot be None"):
            generator._process_input_files()

    def test_process_input_files_raises_error_when_file_not_found(self, generator):
        """
        Tests that _process_input_files raises a ValueError when an input file is not found.
        """
        generator.input_files = self.INPUT_FILES_NOK_NOT_FOUND
        with pytest.raises(FileNotFoundError, match=f"Input file '{self.INPUT_FILES_NOK_NOT_FOUND[0]}' does not exist"):
            generator._process_input_files()

    def test_process_input_files_skips_empty_lines(self, generator, tmp_path):
        """
        Tests that _process_input_files skips empty lines and prints a warning.
        """
        input_file = tmp_path / "input.txt"
        input_file.write_text(f"{self.USER_RECORD_EMPTY}\n{self.USER_RECORD_OK}\n")
        generator.input_files = [str(input_file)]
        generator._process_input_files()

        assert len(generator.processed_user_records) == 1
        assert "jmhurban" in generator.processed_user_records[0]

    def test_process_input_files_skips_malformed_lines(self, generator, tmp_path):
        """
        Tests that _process_input_files skips malformed lines and prints a warning.
        """
        input_file = tmp_path / "input.txt"
        input_file.write_text(f"{self.USER_RECORD_OK}\n{self.USER_RECORD_NOK}\n")
        generator.input_files = [str(input_file)]
        generator._process_input_files()

        assert len(generator.processed_user_records) == 1
        assert "jmhurban" in generator.processed_user_records[0]

    def test_process_input_files_handles_ve_exception_from_generate_username(self, generator, tmp_path, capsys):
        """
        Tests that _process_input_files handles ValueError exceptions raised by _generate_username.
        """
        # This needs to be defined to access the generator part
        input_file = tmp_path / "input.txt"
        input_file.write_text(f"{self.USER_RECORD_OK}\n")
        generator.input_files = [str(input_file)]

        # Mock the _generate_username method to raise a ValueError exception
        def mock_generate_username(*args, **kwargs):
            raise ValueError("Mocked ValueError for testing")
        generator._generate_username = mock_generate_username
        
        generator._process_input_files()

        captured = capsys.readouterr()
        assert "Warning: Skipping line" in captured.out
        assert "ValueError" in captured.out
        assert len(generator.processed_user_records) == 0

    def test_process_input_files_handles_generic_exception_from_generate_username(self, generator, tmp_path, capsys):
        """
        Tests that _process_input_files handles generic exceptions raised by _generate_username.
        """
        # This needs to be defined to access the generator part
        input_file = tmp_path / "input.txt"
        input_file.write_text(f"{self.USER_RECORD_OK}\n")
        generator.input_files = [str(input_file)]

        # Mock the _generate_username method to raise a generic Exception
        def mock_generate_username(*args, **kwargs):
            raise Exception("Mocked generic Exception for testing")
        generator._generate_username = mock_generate_username
        
        generator._process_input_files()

        captured = capsys.readouterr()
        assert "Error processing line" in captured.out
        assert "Exception" in captured.out
        assert len(generator.processed_user_records) == 0

    def test_process_input_files_handles_generic_exception_when_opening_file(self, generator, tmp_path, capsys, monkeypatch):
        """
        Tests that _process_input_files handles generic exceptions raised when opening input files.
        """
        # This needs to be defined to access the open file part
        input_file = tmp_path / "input.txt"
        input_file.write_text(f"{self.USER_RECORD_EMPTY}\n")
        generator.input_files = [str(input_file)]

        # Mock open function to raise an exception when trying to read
        def mock_open_raises_exception(*args, **kwargs):
            raise IOError("Permission denied")
        monkeypatch.setattr("builtins.open", mock_open_raises_exception)

        generator._process_input_files()

        captured = capsys.readouterr()
        assert "Error processing file" in captured.out
        assert "Permission denied" in captured.out


class TestRunMethod:
    """
    Tests for the run function.
    """

    # Test data
    PROCESSED_USER_RECORDS = ["1234:jmhurban:Jozef:Miloslav:Hurban:Legal", "1234:jhurban:Jozef::Hurban:Legal"]

    def test_run_writes_output_file(self, generator, tmp_path, capsys):
        """
        Tests that run function correctly writes processed user records to the output file.
        """
        # No need to define input files as we are mocking _process_input_files
        output_file = tmp_path / "output.txt"
        generator.output_file = str(output_file)
        generator.processed_user_records = self.PROCESSED_USER_RECORDS

        # Mock _process_input_files to avoid dependency on its logic
        def mock_process_input_files(*args, **kwargs):
            pass 
        generator._process_input_files = mock_process_input_files

        generator.run()

        expected_output = self.PROCESSED_USER_RECORDS
        
        with open(output_file, 'r') as f:
            lines = [line.strip() for line in f.readlines()]
            assert lines == expected_output

        captured = capsys.readouterr()
        assert f"Usernames were successfully written to '{output_file}'" in captured.out

    def test_run_handles_file_write_exception(self, generator, tmp_path, capsys, monkeypatch):
        """
        Tests that run function handles exceptions raised when writing to the output file.
        """
        output_file = tmp_path / "output.txt"
        generator.output_file = str(output_file)
        generator.processed_user_records = self.PROCESSED_USER_RECORDS

        # Mock _process_input_files to avoid dependency on its logic
        def mock_process_input_files(*args, **kwargs):
            pass
        generator._process_input_files = mock_process_input_files

        # Mock open function to raise an exception when trying to write
        def mock_open_raises_exception(*args, **kwargs):
            raise IOError("Permission denied")
        monkeypatch.setattr("builtins.open", mock_open_raises_exception)

        generator.run()

        captured = capsys.readouterr()
        assert "Error writing to output file" in captured.out
        assert "Permission denied" in captured.out
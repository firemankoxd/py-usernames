import os
import sys
import json
import subprocess
import shutil
from dicttoxml import dicttoxml
from xml.dom.minidom import parseString

# Set up paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEST_DATA_DIR = os.path.join(BASE_DIR, 'tmp_data')
TEST_RESULT_DIR = os.path.join(BASE_DIR, 'module_test_results')

# Set to False to keep output files for inspection 
# (did not want to include it in input args to keep the script calling as required)
REMOVE_OUTPUT_FILES = False 

def load_test_data(json_path: str) -> dict:
    """Loads test data from a JSON file."""
    with open(json_path, 'r') as f:
        return json.load(f)

def main():
    if len(sys.argv) != 3:
        # Expecting correct calls for the script, no need to use argparser here
        print("Usage: python test.py <script_to_test> <test_data_json>")
        sys.exit(1)

    script_to_test = sys.argv[1]
    json_file_path = sys.argv[2]

    if not os.path.exists(script_to_test):
        print(f"Error: Test script not found at '{script_to_test}'")
        sys.exit(1)

    if not os.path.exists(json_file_path):
        print(f"Error: Test data file not found at '{json_file_path}'")
        sys.exit(1)

    test_data = load_test_data(json_file_path)
    os.makedirs(TEST_DATA_DIR, exist_ok=True)
    os.makedirs(TEST_RESULT_DIR, exist_ok=True)

    if len(test_data) == 0:
        print("No test cases found in the provided JSON file.")
        sys.exit(1)

    test_results = dict()
    test_report_name = "module_test_report.xml"
    test_report_path = os.path.join(TEST_RESULT_DIR, test_report_name)

    print(f"\nTesting script '{script_to_test}' with test data from '{json_file_path}'\n")
    test_results['tested_script'] = script_to_test
    test_results['test_file'] = json_file_path
    test_results['number_test_cases'] = 0
    test_results['number_passed_test_cases'] = 0
    test_results['number_failed_test_cases'] = 0
    test_results['test_cases'] = dict()

    for test_case in test_data:
        test_case_name = test_case.get('name', 'Unnamed Test Case').replace(" ", "_")
        test_case_output_file_name = test_case.get('expected_output', {}).get('file_name', 'output.txt')

        print(f"[{test_case_name}] Running test case")
        test_results['number_test_cases'] += 1
        test_results['test_cases'][test_case_name] = {
            "input_files": {},
            "expected_output": None,
            "actual_output": None,
            "result": None
        }

        test_case_dir = os.path.join(TEST_DATA_DIR, test_case_name)
        os.makedirs(test_case_dir, exist_ok=True)
        
        cmd_input_files = list()
        for input_file in test_case.get('input_files', []):
            input_file_name = input_file.get("file_name", "input.txt")

            input_file_path = os.path.join(test_case_dir, input_file_name)
            cmd_input_files.append(input_file_path)
            input_file_data = input_file.get("data", [])

            test_results['test_cases'][test_case_name]['input_files'][input_file_name] = input_file_data

            # Create input files with specified content
            with open(input_file_path, 'w') as f:
                f.write("\n".join(input_file_data))

            if not os.path.exists(input_file_path):
                print(f"[{test_case_name}] Error: Input file generation failed: '{input_file_path}'")
                sys.exit(1)

        # Run the script with test case input files
        command = [
            sys.executable,
            script_to_test,
            '-o', os.path.join(test_case_dir, test_case_output_file_name),
            *cmd_input_files
        ]
        subprocess.run(command, capture_output=True, text=True, check=True)
        
        # Validate the results
        expected_output = test_case.get('expected_output', {}).get('data', [])
        with open(os.path.join(test_case_dir, test_case_output_file_name), 'r') as f:
            actual_output = f.read().strip().split("\n")

        test_results['test_cases'][test_case_name]['expected_output'] = expected_output
        test_results['test_cases'][test_case_name]['actual_output'] = actual_output

        test_case_passed = True
        # Check if number of lines is the same
        if len(actual_output) != len(expected_output):
            print(f"[{test_case_name}] Mismatch in number of lines. Expected {len(expected_output)}, got {len(actual_output)}")
            test_case_passed = False

        # Check each line for discrepancies
        for i, (actual, expected) in enumerate(zip(actual_output, expected_output)):
            if actual != expected:
                print(f"[{test_case_name}] Line {i + 1}: Mismatch found:")
                print(f"[{test_case_name}]\t- Expected: {expected}")
                print(f"[{test_case_name}]\t- Actual:   {actual}")
                test_case_passed = False

        if test_case_passed:
            print(f"[{test_case_name}] Test case PASSED.\n")
            test_results['test_cases'][test_case_name]['result'] = 'PASSED'
            test_results['number_passed_test_cases'] += 1
        else:
            print(f"[{test_case_name}] Test case FAILED.\n")
            test_results['test_cases'][test_case_name]['result'] = 'FAILED'
            test_results['number_passed_failed_cases'] += 1

    print(test_results)
    xml = dicttoxml(test_results, custom_root='test_results', attr_type=False)
    xml = parseString(xml).toprettyxml(indent="  ")

    with open(test_report_path, 'w') as f:
        f.write(xml)

    # Clean up created input files
    if REMOVE_OUTPUT_FILES:
        try:
            shutil.rmtree(TEST_DATA_DIR)
        except Exception as e:
            print(f"Error cleaning up test data directory: {e}")

if __name__ == "__main__":
    main()
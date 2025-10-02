# Readme

### Calling the script for username generation:

`py src/ugen.py -o o.txt input_data/input_data1.txt input_data/input_data2.txt input_data/input_data3.txt`

### Unit tests run + coverage generation

`coverage run -m pytest`

### Running the module tests

`py test.py src/ugen.py tests/module_test_data/test_data.json`

Generates report in `module_test_results/module_test_report.xml`
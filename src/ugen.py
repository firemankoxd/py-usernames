import argparse
from UsernameGenerator import UsernameGenerator


parser = argparse.ArgumentParser(description="Generate usernames based on the provided input text files.")
parser.add_argument('-o', '--output', required=True, type=str, help='Path to output text file')
parser.add_argument('input_files', type=str, nargs='+', help='One or more input text files')

if __name__ == "__main__":
    args = parser.parse_args()

    username_generator = UsernameGenerator(args.output, args.input_files)
    username_generator.run()
import argparse
tokens = input().split()
parser = argparse.ArgumentParser()
parser.add_argument("input_path")
parser.add_argument("--output", default="report.json")
args = parser.parse_args(tokens)
print(args.input_path)
print(args.output)

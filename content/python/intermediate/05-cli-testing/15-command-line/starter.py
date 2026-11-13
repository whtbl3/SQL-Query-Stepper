import argparse
tokens = input().split()
parser = argparse.ArgumentParser()
pass  # TODO
args = parser.parse_args(tokens)
print(args.input_path)
print(args.output)

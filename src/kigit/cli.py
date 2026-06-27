import argparse
import sys

from kigit.Schema_Parser import Compare_Schema as cs
from kigit.Schema_Parser.Classes import SchemaDisplaySetting
from kigit.FileFinder import findfile
from kigit.erc import extract_erc
from kigit.FlagParser import parse_detail_flags

def main():
    parser = argparse.ArgumentParser(description="A tool to get the diff of KiCad files.")
    parser.add_argument("c1", type=str, help="Optional. Identifier of the first commit. Will use HEAD if not specified", default=None, nargs="?")
    parser.add_argument("c2", type=str, help="Optional. Identifier of the second commit.", default=None, nargs="?")
    parser.add_argument("--file", type=str, help="Optional, will choose file in working directory if not specified. Name of the file to compare without extension. (example.kicad_sch -> example)")
    parser.add_argument("-e", action="store_true", help="Optional. Uses KiCad CLI to perform an ERC on the local file. Report saved to <filename>-erc.rpt")
    parser.add_argument("--details", type=str, default="WyDtS", help="Optional. Select what details to show. Options are wires (w), symbols (y), symbol details (d), titles (t) and schemas (s).\nEach has three options: Uppercase (Full detail), Lowercase (collapsed detail) and missing (no detail). Default is WyDtS. Order doesn't matter.")
    args = parser.parse_args()

    file = args.file

    if file is None:
        file = findfile()

    if file is not None:
        flags = parse_detail_flags(args.details)

        print(cs.main(args.c1, args.c2, file, flags), end='')
        if args.e:
            print(extract_erc(file.replace(".kicad_sch", "")), end='')

if __name__ == "__main__":
    sys.exit(main())
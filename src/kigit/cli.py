import argparse
import sys

from kigit.Schema_Parser import Compare_Schema
from kigit.FileFinder import findfile
from kigit.FlagParser import parse_detail_flags

def main():
    parser = argparse.ArgumentParser(description="A tool to get the diff of KiCad files.")
    parser.add_argument("c1", type=str, help="Optional. Identifier of the first commit. Will use HEAD if not specified", default=None, nargs="?")
    parser.add_argument("c2", type=str, help="Optional. Identifier of the second commit. Will use Working Directory if not specified", default=None, nargs="?")
    parser.add_argument("--file", type=str, help="Optional, will choose file in working directory if not specified. Name of the file to compare without extension. (example.kicad_sch -> example)")
    parser.add_argument("-e", action="store_true", help="Optional. Uses KiCad CLI to perform an ERC comparison to idetify errors.")
    
    group_w = parser.add_mutually_exclusive_group()
    group_w.add_argument("-w", "--wires", dest="w", action="store_false", default=None, help="Show collapsed details for wires.")
    group_w.add_argument("-W", "--Wires", dest="w", action="store_true", default=None, help="Show full details for wires.")

    group_s = parser.add_mutually_exclusive_group()
    group_s.add_argument("-y", "--symbols", dest="y", action="store_false", default=None, help="Show collapsed details for symbols.")
    group_s.add_argument("-Y", "--Symbols", dest="y", action="store_true", default=None, help="Show full details for symbols.")

    group_t = parser.add_mutually_exclusive_group()
    group_t.add_argument("-t", "--titles", dest="t", action="store_false", default=None, help="Show collapsed details for titles.")
    group_t.add_argument("-T", "--Titles", dest="t", action="store_true", default=None, help="Show full details for titles.")

    group_t = parser.add_mutually_exclusive_group()
    group_t.add_argument("-s", "--subsheets", dest="s", action="store_false", default=None, help="Show collapsed details for Subsheets.")
    group_t.add_argument("-S", "--Subsheets", dest="s", action="store_true", default=None, help="Show full details for Subsheets.")

    #parser.add_argument("-v", "--verbose", action="store_true", help="Show exhaustive details.")
    parser.add_argument("-r", "--raw", action="store_true", help="Gives raw output formatted in Tab-Separated Values (TSV).")
    #parser.add_argument("-c", "--csv", action="store_true", help="Gives output formatted in CSV.")
    args = parser.parse_args()

    file = args.file

    if file is None:
        file = findfile()

    if file is not None:
        flags = parse_detail_flags(args)

        Compare_Schema.compare_commits(args.c1, args.c2, file, flags)

if __name__ == "__main__":
    sys.exit(main())
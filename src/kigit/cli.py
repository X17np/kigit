import argparse
import os, os.path
import sys
import subprocess

from kigit import diff_netcount

from kigit import parser as wire_parser



def main():
    parser = argparse.ArgumentParser(description="A tool to get the diff of KiCad files.")
    parser.add_argument("-w", action="store_true", help="Returns the amount of removed and added wires.")
    parser.add_argument("-d", action="store_true", help="Returns the amount of netlist changes.")
    parser.add_argument("--localfile", type=str, help="Name of the local file. Required for -w.")
    parser.add_argument("--gitpath", type=str, help="Path of the file in the repository. Required for -w.")
    parser.add_argument("--remote", type=str, help="Name of the remote. Default 'origin'. Only used for -w.", default="origin")
    parser.add_argument("--branch", type=str, help="Name of the branch. Default 'main'. Only used for -w.", default="main")
    args = parser.parse_args()

    if args.d == True:
        diff_netcount.main()
    elif args.w == True:
        if args.localfile is None or args.gitpath is None:
            print(f"\033[91mMissing arguments!\033[0m")
        else:
            print(wire_parser.return_comparison(args.localfile, args.gitpath, args.remote, args.branch))

if __name__ == "__main__":
    sys.exit(main())

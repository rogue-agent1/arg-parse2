#!/usr/bin/env python3
"""arg_parse2 - Lightweight CLI argument parser with flags, options, and subcommands."""
import sys

class Arg:
    def __init__(self, name, short=None, type=str, default=None, required=False, help=""):
        self.name, self.short, self.type = name, short, type
        self.default, self.required, self.help = default, required, help

class ArgParser:
    def __init__(self, name="", desc=""):
        self.name, self.desc = name, desc
        self.args = []
        self.positional = []
        self.subcommands = {}
    def add(self, name, **kwargs):
        self.args.append(Arg(name, **kwargs))
    def add_positional(self, name, type=str):
        self.positional.append(Arg(name, type=type))
    def subcommand(self, name, desc=""):
        sub = ArgParser(name, desc)
        self.subcommands[name] = sub
        return sub
    def parse(self, argv):
        result = {}
        for a in self.args: result[a.name] = a.default
        pos_idx = 0
        i = 0
        while i < len(argv):
            tok = argv[i]
            if tok in self.subcommands:
                result["_sub"] = tok
                sub_result = self.subcommands[tok].parse(argv[i+1:])
                result.update(sub_result)
                return result
            matched = False
            for a in self.args:
                if tok == f"--{a.name}" or (a.short and tok == f"-{a.short}"):
                    if a.type == bool:
                        result[a.name] = True
                    else:
                        i += 1
                        result[a.name] = a.type(argv[i])
                    matched = True
                    break
            if not matched and not tok.startswith("-"):
                if pos_idx < len(self.positional):
                    p = self.positional[pos_idx]
                    result[p.name] = p.type(tok)
                    pos_idx += 1
            i += 1
        for a in self.args:
            if a.required and result.get(a.name) is None:
                raise ValueError(f"Missing required: --{a.name}")
        return result

def test():
    p = ArgParser("test", "A test CLI")
    p.add("verbose", short="v", type=bool, default=False)
    p.add("output", short="o", type=str, default="out.txt")
    p.add("count", short="n", type=int, default=1)
    p.add_positional("file")
    r = p.parse(["-v", "--output", "result.txt", "-n", "5", "input.txt"])
    assert r["verbose"] is True
    assert r["output"] == "result.txt"
    assert r["count"] == 5
    assert r["file"] == "input.txt"
    sub = p.subcommand("run")
    sub.add("jobs", type=int, default=1)
    r2 = p.parse(["run", "--jobs", "4"])
    assert r2["_sub"] == "run"
    assert r2["jobs"] == 4
    print("arg_parse2: all tests passed")

if __name__ == "__main__":
    test() if "--test" in sys.argv else print("Usage: arg_parse2.py --test")

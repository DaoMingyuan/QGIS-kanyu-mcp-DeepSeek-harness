"""Map filename suffixes to canonical grammar labels for native code surfaces.

Derived from DeepSeek Harness packages/util/code-language/src/index.ts at
841f76d3c51966375ebed9b25512ebce4ac02079.

MIT License

Copyright (c) 2026 DeepSeek

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""

_LANGUAGE_EXTENSIONS = {
    "typescript": ("ts", "tsx", "mts", "cts"),
    "javascript": ("js", "jsx", "mjs", "cjs"),
    "shellscript": ("sh", "bash", "zsh"),
    "fish": ("fish",),
    "json": ("json", "jsonc", "jsonl", "ndjson", "ipynb"),
    "csv": ("csv",),
    "python": ("py", "pyw", "pyi"),
    "ruby": ("rb", "rake", "gemspec"),
    "go": ("go",),
    "rust": ("rs",),
    "java": ("java",),
    "c": ("c", "h"),
    "cpp": ("cc", "cpp", "cxx", "hh", "hpp", "hxx"),
    "csharp": ("cs",),
    "kotlin": ("kt", "kts"),
    "swift": ("swift",),
    "php": ("php",),
    "yaml": ("yaml", "yml"),
    "toml": ("toml",),
    "ini": ("ini", "conf", "cfg", "properties"),
    "dotenv": ("env",),
    "log": ("log",),
    "diff": ("diff", "patch"),
    "http": ("http",),
    "markdown": ("md", "markdown"),
    "mdx": ("mdx",),
    "rst": ("rst",),
    "latex": ("tex", "sty", "cls"),
    "bibtex": ("bib",),
    "asciidoc": ("adoc",),
    "html": ("html", "htm", "xhtml"),
    "css": ("css",),
    "scss": ("scss",),
    "less": ("less",),
    "sql": ("sql",),
    "xml": ("xml", "xsd", "xsl", "xslt", "plist", "svg"),
    "lua": ("lua",),
    "bat": ("bat", "cmd"),
    "powershell": ("ps1", "psm1", "psd1"),
    "r": ("r",),
    "julia": ("jl",),
    "dart": ("dart",),
    "scala": ("scala",),
    "clojure": ("clj", "cljs", "edn"),
    "erlang": ("erl", "hrl"),
    "elixir": ("ex", "exs"),
    "haskell": ("hs",),
    "fsharp": ("fs", "fsi", "fsx"),
    "vb": ("vb",),
    "perl": ("pl", "pm"),
    "verilog": ("v",),
    "system-verilog": ("sv", "svh"),
    "graphql": ("graphql", "gql"),
    "proto": ("proto",),
    "hcl": ("tf", "tfvars", "hcl"),
    "nix": ("nix",),
    "vue": ("vue",),
    "svelte": ("svelte",),
    "make": ("makefile", "mk"),
    "cmake": ("cmake",),
    "groovy": ("gradle", "groovy"),
}

_LANGUAGE_BY_EXTENSION = {
    extension: language
    for language, extensions in _LANGUAGE_EXTENSIONS.items()
    for extension in extensions
}

_SHORT_BY_LANGUAGE = {
    "typescript": "ts",
    "javascript": "js",
    "shellscript": "sh",
    "fish": "fish",
    "json": "json",
    "csv": "csv",
    "python": "py",
    "ruby": "rb",
    "go": "go",
    "rust": "rs",
    "java": "java",
    "c": "c",
    "cpp": "cpp",
    "csharp": "cs",
    "kotlin": "kotlin",
    "swift": "swift",
    "php": "php",
    "yaml": "yaml",
    "toml": "toml",
    "ini": "ini",
    "dotenv": "env",
    "log": "log",
    "diff": "diff",
    "http": "http",
    "markdown": "md",
    "mdx": "mdx",
    "rst": "rst",
    "latex": "tex",
    "bibtex": "bib",
    "asciidoc": "adoc",
    "html": "html",
    "css": "css",
    "scss": "scss",
    "less": "less",
    "sql": "sql",
    "xml": "xml",
    "lua": "lua",
    "bat": "bat",
    "powershell": "ps1",
    "r": "r",
    "julia": "jl",
    "dart": "dart",
    "scala": "scala",
    "clojure": "clj",
    "erlang": "erl",
    "elixir": "ex",
    "haskell": "hs",
    "fsharp": "fs",
    "vb": "vb",
    "perl": "pl",
    "verilog": "v",
    "system-verilog": "sv",
    "graphql": "graphql",
    "proto": "proto",
    "hcl": "hcl",
    "nix": "nix",
    "vue": "vue",
    "svelte": "svelte",
    "make": "make",
    "cmake": "cmake",
    "groovy": "groovy",
}

_READ_LANG_BY_EXTENSION = {
    "tsx": "tsx",
    "jsx": "jsx",
    "tf": "tf",
    "tfvars": "tfvars",
    "gradle": "gradle",
}

CODE_HIGHLIGHT_EXTENSIONS = tuple(_LANGUAGE_BY_EXTENSION)


def _extension_for_path(path: str) -> str | None:
    base = path.replace("\\", "/").rsplit("/", 1)[-1]
    return base.rsplit(".", 1)[1].lower() if "." in base else None


def language_for_path(path: str) -> str | None:
    return _LANGUAGE_BY_EXTENSION.get(_extension_for_path(path))


def read_lang_hint_for_path(path: str) -> str | None:
    extension = _extension_for_path(path)
    language = _LANGUAGE_BY_EXTENSION.get(extension)
    if language is None:
        return None
    return _READ_LANG_BY_EXTENSION.get(extension, _SHORT_BY_LANGUAGE[language])


__all__ = ["CODE_HIGHLIGHT_EXTENSIONS", "language_for_path", "read_lang_hint_for_path"]

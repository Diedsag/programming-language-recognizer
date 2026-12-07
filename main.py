import argparse
import sys
from pathlib import Path

from lexis import LexicalAnalyzer, TW, TL
from syntax import SyntaxAnalyzer


DEFAULT_SOURCE = "input.txt"


def read_source(source: str) -> str:
    if source == "-":
        return sys.stdin.read()
    return Path(source).read_text(encoding="utf-8-sig")


def format_pairs(pairs) -> str:
    return " ".join(f"({n},{k})" for n, k in pairs)


def write_output(path: Path, text: str, source: str, ap: argparse.ArgumentParser) -> None:
    if source != "-":
        src = Path(source)
        if path.exists() and src.exists() and path.resolve() == src.resolve():
            ap.error("выходной файл совпадает с исходным")

    path.write_text(text, encoding="utf-8")


def print_tables(keywords, delimiters, numbers, identifiers) -> None:
    tables = (
        ("Служебные слова", keywords),
        ("Ограничители", delimiters),
        ("Числа", numbers),
        ("Идентификаторы", identifiers),
    )

    for n, (title, entries) in enumerate(tables, 1):
        print(f"{n}. {title}", file=sys.stderr)
        for index, entry in enumerate(entries, 1):
            print(f"  {index}: {entry}", file=sys.stderr)


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Распознаватель модельного языка, вариант 27"
    )

    ap.add_argument(
        "source",
        nargs="?",
        default=DEFAULT_SOURCE,
        help="файл исходной программы; '-' для stdin; по умолчанию input.txt",
    )

    ap.add_argument(
        "-o",
        "--output",
        type=Path,
        help="записать пары лексем в файл",
    )

    ap.add_argument(
        "--lex-only",
        action="store_true",
        help="выполнить только лексический анализ",
    )

    ap.add_argument(
        "--tables",
        action="store_true",
        help="показать таблицы лексем в stderr",
    )

    args = ap.parse_args()

    try:
        text = read_source(args.source)
    except (OSError, UnicodeError) as e:
        print(f"Ошибка: {e}", file=sys.stderr)
        return 1

    if args.lex_only:
        la = LexicalAnalyzer()
        la.get_string(text)
        la.scan()

        if la.error:
            print(f"Lexic error", file=sys.stderr)
            return 1

        pairs_text = format_pairs(la.result)

        if args.output:
            try:
                write_output(args.output, pairs_text + "\n", args.source, ap)
            except OSError as e:
                print(f"{e}", file=sys.stderr)
                return 1
        else:
            print(pairs_text)

        if args.tables:
            print_tables(TW, TL, la.TN, la.TI)

        return 0

    sa = SyntaxAnalyzer()
    ok = sa.parse(text)

    if not ok:
        print(f"{sa.error_message}", file=sys.stderr)
        return 1
    print("OK")

    if args.output:
        pairs_text = format_pairs(sa.lexemes)
        try:
            write_output(args.output, pairs_text + "\n", args.source, ap)
        except OSError as e:
            print(f"{e}", file=sys.stderr)
            return 1

    if args.tables:
        print_tables(TW, TL, sa.L_A.TN, sa.L_A.TI)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
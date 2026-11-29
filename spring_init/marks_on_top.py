"""fzf bindings that keep marked rows at the top of a multi-select list.

fzf cannot move rows by itself, so TAB reloads the list from a file with the
marked rows first. A reload drops every mark, so the `load` event marks the
first N rows again, N being the count saved before the reload. An optional
placeholder row (such as "(none)") is listed only while nothing is marked.
"""

import shlex
from pathlib import Path

ROWS_FILE = "rows"
ORDER_FILE = "order"
COUNT_FILE = "count"
PLACEHOLDER_FILE = "placeholder"
REORDER_SCRIPT = "reorder.sh"
REMARK_SCRIPT = "remark.sh"

# Args: rows file (natural order), order file to write, marked rows, count file,
# placeholder file (hidden while something is marked; empty when there is none).
# With nothing marked fzf hands over the row under the cursor, so the count decides.
REORDER = """\
rows=$1 order=$2 picked=$3 count=$4 placeholder=$5
marked=${FZF_SELECT_COUNT:-0}
if [ "$marked" -eq 0 ]; then
  cp "$rows" "$order"
else
  { cat "$picked"; grep -vxFf "$picked" "$rows" | grep -vxFf "$placeholder"; } > "$order"
fi
echo "$marked" > "$count"
printf "reload(cat '%s')" "$order"
"""

# Arg: count file. Prints the actions that mark the first N rows.
REMARK = """\
marked=$(cat "$1")
i=1
while [ "$i" -le "$marked" ]; do
  printf 'pos(%d)+toggle+' "$i"
  i=$((i + 1))
done
printf 'first'
"""


def write_lines(path: Path, lines: list[str]) -> None:
    path.write_text("".join(f"{line}\n" for line in lines))


def binds(workdir: Path, lines: list[str], marked: int,
          placeholder: str | None = None) -> list[str]:
    """fzf options for rows given in natural order, the first `marked` shown marked."""
    write_lines(workdir / ROWS_FILE, lines)
    write_lines(workdir / PLACEHOLDER_FILE, [placeholder] if placeholder is not None else [])
    (workdir / COUNT_FILE).write_text(f"{marked}\n")
    (workdir / REORDER_SCRIPT).write_text(REORDER)
    (workdir / REMARK_SCRIPT).write_text(REMARK)
    reorder = _sh(workdir / REORDER_SCRIPT, workdir / ROWS_FILE, workdir / ORDER_FILE,
                  "{+f}", workdir / COUNT_FILE, workdir / PLACEHOLDER_FILE)
    remark = _sh(workdir / REMARK_SCRIPT, workdir / COUNT_FILE)
    return ["--bind", f"tab:toggle+clear-query+transform({reorder})",
            "--bind", f"load:transform({remark})"]


def _sh(script: Path, *args) -> str:
    quoted = (a if a == "{+f}" else shlex.quote(str(a)) for a in args)
    return " ".join(["sh", shlex.quote(str(script)), *quoted])

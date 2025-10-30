from __future__ import annotations

from typing import List, Dict, Tuple


FRENCH_MONTHS = [
    "janvier", "février", "fevrier", "mars", "avril", "mai", "juin",
    "juillet", "août", "aout", "septembre", "octobre", "novembre", "décembre", "decembre"
]


def _is_year_line(token: str) -> bool:
    t = token.strip()
    return any(y in t for y in ["2022", "2023", "2024", "2025", "2026"])  # keep in sync with caller


def _is_termined(token: str) -> bool:
    return "terminé" in token.lower()


def _is_slash_score(token: str) -> bool:
    letters = "abcdefghijklmnopqrstuvwxyz"
    if "/" not in token:
        return False
    return not any(ch in letters for ch in token)


def _is_int(s: str) -> bool:
    try:
        int(s)
        return True
    except Exception:
        return False


def _check_num(seq: str) -> bool:
    parts = seq.strip().split()
    if len(parts) < 4:
        return False
    return _is_int(parts[1]) and _is_int(parts[3])


def parse_last_matches_from_lines(raw_lines: List[str], team: str, nb_to_analyze: int = 20) -> Tuple[List[Dict], List[str]]:
    """
    Re-implements the string-munging logic to produce both structured data and the legacy list-of-strings.
    """
    team_l = team.lower()
    list_of_result: List[str] = []
    current_period: str | None = None

    # build legacy strings using the same grouping logic: 4 tokens per match
    index = 1
    string = ""
    change = False

    for i in range(len(raw_lines)):
        token = raw_lines[i]
        if any(m in token.lower() for m in FRENCH_MONTHS) and any(y in token for y in ["2022", "2023", "2024", "2025", "2026"]):
            current_period = token.strip()
        if _is_year_line(token) or _is_termined(token) or _is_slash_score(token.lower()):
            continue
        else:
            tok = token.replace(" ", "-")
            if (not _is_int(tok)) and tok in string:
                # extend with tail when team names have spaces
                parts = tok.split()
                if len(parts) >= 2:
                    tok = " ".join(parts[2:])
                string += tok + " "
            else:
                string += tok + " "

            if index % 4 == 0 and index > 0:
                check_str = string.split(" ")
                not_nb = 0
                lst = []
                for s in check_str:
                    if len(lst) > 4:
                        lst = []
                        break
                    if not _is_int(s):
                        not_nb += 1
                        lst.append(s.lower())
                    else:
                        not_nb = 0
                    if not_nb == 2:
                        index -= 1
                        change = True
                    if not_nb == 3 and len(lst) >= 2:
                        ss = string.lower()
                        string = ss.replace(lst[0], "", 1).replace(lst[1], "", 1)
                        index -= 1
                        change = True

                if (index == 4 or (change and index == 2)) and len(string.split()) == 4 and "/" not in string.strip().lower():
                    if _check_num(string.strip().lower()):
                        list_of_result.append(string.strip().lower())
                    string = ""
                    change = False
                    index = 0
            if len(list_of_result) >= nb_to_analyze:
                break
            index += 1

    # build structured matches from legacy strings, preserving order and period labels
    structured: List[Dict] = []
    # we cannot perfectly align each match to the correct period if periods shift mid-list;
    # we will attach the latest seen period label to all until a new label is encountered during scan.
    # Above we tracked only the most recent label; store it in payload-level as well.
    for item in list_of_result:
        parts = item.split()
        if len(parts) != 4:
            continue
        home, hs, away, as_ = parts
        try:
            structured.append(
                {
                    "period": current_period,  # may be None; kept for traceability
                    "home": home.replace("-", " "),
                    "away": away.replace("-", " "),
                    "score": {"home": int(hs), "away": int(as_)},
                    "raw": item,
                }
            )
        except Exception:
            continue

    return structured, list_of_result



from backend.schemas.saris_log import Run, SarisLog

CONTEST_TAG = '@contest'
PROBLEM_TAG = '@p'
TEAM_TAG = '@t'
SUBMISSION_TAG = '@s'
REAL_TEAM_NAME = '@RTN'
LEGACY_FREEZE_MINUTES = 90


def parse_unfreeze_log(data: str, freeze_minutes: int | None = None) -> SarisLog:
    # Some Codeforces exports include a Ctrl-Z marker before the first record.
    data = data.strip(' \t\r\n\ufeff\x1a')
    if not data:
        raise ValueError('Вставьте лог разморозки')
    if data.startswith('@') and freeze_minutes is None:
        raise ValueError('Укажите минуту заморозки для лога Codeforces')

    try:
        if data.startswith('@') and freeze_minutes is not None:
            return parse_codeforces_log_into_saris(data, freeze_minutes)
        return SarisLog.model_validate_json(data)
    except (KeyError, ValueError) as exc:
        raise ValueError('Не удалось прочитать лог S4RiS или экспорт Codeforces') from exc


def parse_codeforces_log_into_saris(
    data: str, freeze_minutes: int = LEGACY_FREEZE_MINUTES
) -> SarisLog:
    params = {
        'contestName': '',
        'freezeTimeMinutesFromStart': freeze_minutes,
        'problemLetters': [],
        'contestants': [],
        'runs': [],
    }

    contestants_by_ids = {}
    team_by_real_name = {}

    for line in data.splitlines():
        parts = line.strip().split()
        if not parts:
            continue
        type_, *other = parts

        if type_ == CONTEST_TAG:
            params['contestName'] = ' '.join(other)
            continue

        if type_ == REAL_TEAM_NAME:
            handle, *team_name = other
            team_name = ' '.join(team_name)
            team_by_real_name[handle] = team_name
            continue

        other = ' '.join(other)

        if type_ == SUBMISSION_TAG:
            team_id, problem_char, _, time_from_start, verdict = other.split(",")
            if verdict == 'CE':
                continue

            run = Run(
                contestant=contestants_by_ids[team_id],
                problemLetter=problem_char,
                timeMinutesFromStart=int(time_from_start) // 60,
                success=(verdict == 'OK')
            )
            params['runs'].append(run)
        elif type_ == TEAM_TAG:
            team_id, *_, team_name = other.split(",")
            handle = team_name.partition('=')[2] or team_name
            real_team_name = (
                team_by_real_name.get(team_name) or team_by_real_name.get(handle, handle)
            )
            contestants_by_ids[team_id] = real_team_name
            params['contestants'].append(real_team_name)
        elif type_ == PROBLEM_TAG:
            char, *_ = other.split(",")
            params['problemLetters'].append(char)

    return SarisLog(**params)

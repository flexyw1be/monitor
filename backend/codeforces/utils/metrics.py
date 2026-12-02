from collections import Counter
from typing import Any

PENDING_VERDICTS = {None, "TESTING", "SUBMITTED"}
TEST_FAILURE_VERDICTS = {
    "WRONG_ANSWER",
    "PRESENTATION_ERROR",
    "RUNTIME_ERROR",
    "TIME_LIMIT_EXCEEDED",
    "MEMORY_LIMIT_EXCEEDED",
    "IDLENESS_LIMIT_EXCEEDED",
}


def problem_metrics(index: str, total_teams: int, name: str | None = None) -> dict[str, Any]:
    return {
        "index": index,
        "name": name or f"Problem {index}",
        "solvedCount": 0,
        "attemptedCount": 0,
        "totalTeams": total_teams,
        "solveRate": 0.0,
        "attemptSolveRate": 0.0,
        "totalSubmissions": 0,
        "acceptedSubmissions": 0,
        "rejectedSubmissions": 0,
        "submissionAcceptRate": 0.0,
    }


def calculate_contest_metrics(
    standings: dict[str, Any] | None = None,
    submissions: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Calculate scoreboard statistics and highlights from cached Codeforces data."""
    standings_result = standings.get("result", {}) if isinstance(standings, dict) else {}
    rows = standings_result.get("rows", [])
    problems_meta = standings_result.get("problems", [])
    contest = standings_result.get("contest", {})
    total_teams = len(rows)
    participants = {
        member["handle"].casefold()
        for row in rows
        for member in row.get("party", {}).get("members", [])
        if member.get("handle")
    }
    total_participants = (
        len(participants) if participants or standings_result.get("rows") == [] else None
    )

    standings_solved = 0
    standings_submissions = 0
    problem_stats: dict[str, dict[str, Any]] = {}

    for idx, prob in enumerate(problems_meta):
        p_index = prob.get("index", str(idx))
        problem_stats[p_index] = problem_metrics(p_index, total_teams, prob.get("name"))

    for row in rows:
        results = row.get("problemResults", [])
        for idx, res in enumerate(results):
            pts = res.get("points", 0)
            rejected = res.get("rejectedAttemptCount", 0)
            is_solved = pts > 0
            has_attempts = is_solved or rejected > 0

            if is_solved:
                standings_solved += 1
                standings_submissions += 1
            standings_submissions += rejected

            p_index = (
                problems_meta[idx].get("index", str(idx))
                if idx < len(problems_meta)
                else str(idx)
            )
            if p_index not in problem_stats:
                problem_stats[p_index] = problem_metrics(p_index, total_teams)
            stat = problem_stats[p_index]
            if is_solved:
                stat["solvedCount"] += 1
                stat["acceptedSubmissions"] += 1
                stat["totalSubmissions"] += 1
            if has_attempts:
                stat["attemptedCount"] += 1
            stat["rejectedSubmissions"] += rejected
            stat["totalSubmissions"] += rejected

    raw_subs = submissions or []
    submissions_by_problem: dict[str, list[dict[str, Any]]] = {}
    for sub in raw_subs:
        if p_index := sub.get("problemIndex"):
            submissions_by_problem.setdefault(p_index, []).append(sub)

    for p_index, attempts in submissions_by_problem.items():
        if p_index not in problem_stats:
            problem_stats[p_index] = problem_metrics(p_index, total_teams)

        stat = problem_stats[p_index]
        # Standings collapse repeated submissions from the same team.
        accepted = [sub for sub in attempts if sub.get("verdict") == "OK"]
        stat["totalSubmissions"] = len(attempts)
        stat["acceptedSubmissions"] = len(accepted)
        stat["rejectedSubmissions"] = sum(
            sub.get("verdict") not in PENDING_VERDICTS and sub.get("verdict") != "OK"
            for sub in attempts
        )

        if not rows:
            teams = {sub.get("teamHandle") or sub.get("teamName") for sub in attempts}
            solved_teams = {sub.get("teamHandle") or sub.get("teamName") for sub in accepted}
            stat["attemptedCount"] = len(teams - {None, ""})
            stat["solvedCount"] = len(solved_teams - {None, ""})

    # Compute percentages for problems
    for stat in problem_stats.values():
        if total_teams > 0:
            stat["solveRate"] = round((stat["solvedCount"] / total_teams) * 100, 1)
        if stat["attemptedCount"] > 0:
            stat["attemptSolveRate"] = round(
                (stat["solvedCount"] / stat["attemptedCount"]) * 100, 1
            )
            if not total_teams:
                stat["solveRate"] = stat["attemptSolveRate"]
        evaluated_submissions = stat["acceptedSubmissions"] + stat["rejectedSubmissions"]
        if evaluated_submissions:
            stat["submissionAcceptRate"] = round(
                100 * stat["acceptedSubmissions"] / evaluated_submissions, 1
            )

    total_submissions = max(len(raw_subs), standings_submissions)

    # Programming languages breakdown
    lang_counter: Counter[str] = Counter()
    verdict_counter: Counter[str] = Counter()

    for sub in raw_subs:
        lang = sub.get("programmingLanguage")
        if lang:
            lang_counter[lang] += 1
        verdict = sub.get("verdict")
        if verdict:
            verdict_counter[verdict] += 1

    total_lang_subs = sum(lang_counter.values())
    languages: dict[str, dict[str, Any]] = {
        lang: {
            "count": count,
            "percentage": round((count / total_lang_subs) * 100, 1) if total_lang_subs > 0 else 0.0,
        }
        for lang, count in lang_counter.most_common()
    }

    # Verdicts breakdown (Accepted / Rejected)
    if verdict_counter:
        accepted_count = verdict_counter.get("OK", 0)
        rejected_count = sum(
            cnt for v, cnt in verdict_counter.items() if v != "OK" and v not in PENDING_VERDICTS
        )
        evaluated = accepted_count + rejected_count
        accepted_pct = round((accepted_count / evaluated) * 100, 1) if evaluated > 0 else 0.0
        rejected_pct = round((rejected_count / evaluated) * 100, 1) if evaluated > 0 else 0.0
        by_verdict = dict(verdict_counter.most_common())
    else:
        accepted_count = standings_solved
        rejected_count = max(0, standings_submissions - standings_solved)
        evaluated = accepted_count + rejected_count
        accepted_pct = round((accepted_count / evaluated) * 100, 1) if evaluated > 0 else 0.0
        rejected_pct = round((rejected_count / evaluated) * 100, 1) if evaluated > 0 else 0.0
        by_verdict = {"OK": accepted_count, "REJECTED": rejected_count} if evaluated > 0 else {}

    problems_list = sorted(problem_stats.values(), key=lambda p: str(p.get("index", "")))
    most_popular = max(
        (p for p in problems_list if p["totalSubmissions"]),
        key=lambda p: p["totalSubmissions"],
        default=None,
    )
    highest_acceptance = max(
        (p for p in problems_list if p["acceptedSubmissions"] + p["rejectedSubmissions"]),
        key=lambda p: p["acceptedSubmissions"] / (
            p["acceptedSubmissions"] + p["rejectedSubmissions"]
        ),
        default=None,
    )
    first_accepted = min(
        (
            sub
            for sub in raw_subs
            if sub.get("verdict") == "OK"
            and sub.get("problemIndex")
            and sub.get("relativeTimeSeconds") is not None
        ),
        key=lambda sub: (sub["relativeTimeSeconds"], sub["id"]),
        default=None,
    )
    # A test failure happens on the test immediately after the ones that passed.
    max_failed_test = max(
        (
            sub["passedTestCount"] + 1
            for sub in raw_subs
            if sub.get("verdict") in TEST_FAILURE_VERDICTS
            and sub.get("passedTestCount") is not None
        ),
        default=None,
    )
    top_language = next(iter(languages), None)
    problems_solved = standings_solved if rows else sum(p["solvedCount"] for p in problems_list)

    return {
        "problemsSolved": problems_solved,
        "submissionsMade": total_submissions,
        "totalSubmissions": total_submissions,
        "verdicts": {
            "accepted": accepted_count,
            "rejected": rejected_count,
            "acceptedPercentage": accepted_pct,
            "rejectedPercentage": rejected_pct,
            "byVerdict": by_verdict,
        },
        "languages": languages,
        "problems": problems_list,
        "totalTeams": total_teams,
        "totalParticipants": total_participants,
        "contestDurationSeconds": contest.get("durationSeconds"),
        "contestStartTimeSeconds": contest.get("startTimeSeconds"),
        "firstAccepted": {
            "problemIndex": first_accepted["problemIndex"],
            "teamName": first_accepted.get("teamName") or first_accepted.get("teamHandle"),
        } if first_accepted else None,
        "maxFailedTest": max_failed_test,
        "mostPopularProblem": most_popular,
        "highestAcceptanceProblem": highest_acceptance,
        "topLanguage": {"name": top_language, **languages[top_language]} if top_language else None,
    }

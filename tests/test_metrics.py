from backend.codeforces.utils.metrics import calculate_contest_metrics


def test_empty_metrics() -> None:
    stats = calculate_contest_metrics(None, None)
    assert stats["problemsSolved"] == 0
    assert stats["submissionsMade"] == 0
    assert stats["totalSubmissions"] == 0
    assert stats["verdicts"]["accepted"] == 0
    assert stats["verdicts"]["rejected"] == 0
    assert stats["verdicts"]["acceptedPercentage"] == 0.0
    assert stats["verdicts"]["rejectedPercentage"] == 0.0
    assert stats["languages"] == {}
    assert stats["problems"] == []
    assert stats["totalTeams"] == 0
    assert stats["totalParticipants"] is None
    assert stats["contestDurationSeconds"] is None
    assert stats["firstAccepted"] is None
    assert stats["maxFailedTest"] is None
    assert stats["mostPopularProblem"] is None
    assert stats["highestAcceptanceProblem"] is None
    assert stats["topLanguage"] is None


def test_standings_metrics() -> None:
    standings = {
        "result": {
            "problems": [
                {"index": "A", "name": "Problem A"},
                {"index": "B", "name": "Problem B"},
            ],
            "rows": [
                {
                    "problemResults": [
                        {"points": 1, "rejectedAttemptCount": 1},  # Solved after 1 fail (2 tries)
                        {"points": 0, "rejectedAttemptCount": 2},  # Failed 2 times (2 tries)
                    ]
                },
                {
                    "problemResults": [
                        {"points": 1, "rejectedAttemptCount": 0},  # Solved on 1st try (1 try)
                        {"points": 1, "rejectedAttemptCount": 3},  # Solved after 3 fails (4 tries)
                    ]
                },
            ],
        }
    }

    stats = calculate_contest_metrics(standings, None)

    assert stats["totalTeams"] == 2
    assert stats["problemsSolved"] == 3
    assert stats["totalSubmissions"] == 9  # (1+1) + (0+2) + (1+0) + (1+3) = 9
    assert stats["submissionsMade"] == 9

    # Verdicts calculated from standings
    assert stats["verdicts"]["accepted"] == 3
    assert stats["verdicts"]["rejected"] == 6
    assert stats["verdicts"]["acceptedPercentage"] == 33.3
    assert stats["verdicts"]["rejectedPercentage"] == 66.7

    # Problem A: both teams solved it (2/2 = 100%)
    prob_a = next(p for p in stats["problems"] if p["index"] == "A")
    assert prob_a["name"] == "Problem A"
    assert prob_a["solvedCount"] == 2
    assert prob_a["attemptedCount"] == 2
    assert prob_a["totalTeams"] == 2
    assert prob_a["solveRate"] == 100.0
    assert prob_a["attemptSolveRate"] == 100.0
    assert prob_a["totalSubmissions"] == 3
    assert prob_a["acceptedSubmissions"] == 2
    assert prob_a["rejectedSubmissions"] == 1
    assert prob_a["submissionAcceptRate"] == 66.7

    # Problem B: 1 out of 2 teams solved it (1/2 = 50%)
    prob_b = next(p for p in stats["problems"] if p["index"] == "B")
    assert prob_b["solvedCount"] == 1
    assert prob_b["attemptedCount"] == 2
    assert prob_b["solveRate"] == 50.0
    assert prob_b["attemptSolveRate"] == 50.0
    assert prob_b["totalSubmissions"] == 6
    assert prob_b["acceptedSubmissions"] == 1
    assert prob_b["rejectedSubmissions"] == 5


def test_submissions_metrics_and_languages() -> None:
    submissions = [
        {"id": 1, "problemIndex": "A", "programmingLanguage": "Python", "verdict": "OK", "teamHandle": "team1"},
        {"id": 2, "problemIndex": "A", "programmingLanguage": "C++", "verdict": "WRONG_ANSWER", "teamHandle": "team2"},
        {"id": 3, "problemIndex": "B", "programmingLanguage": "Python", "verdict": "TIME_LIMIT_EXCEEDED", "teamHandle": "team1"},
        {"id": 4, "problemIndex": "B", "programmingLanguage": "Java", "verdict": "OK", "teamHandle": "team3"},
        {"id": 5, "problemIndex": "A", "programmingLanguage": "Python", "verdict": "TESTING", "teamHandle": "team2"},
    ]

    stats = calculate_contest_metrics(None, submissions)

    assert stats["totalSubmissions"] == 5

    # 3 Python, 1 C++, 1 Java
    langs = stats["languages"]
    assert "Python" in langs
    assert langs["Python"]["count"] == 3
    assert langs["Python"]["percentage"] == 60.0

    assert "C++" in langs
    assert langs["C++"]["count"] == 1
    assert langs["C++"]["percentage"] == 20.0

    assert "Java" in langs
    assert langs["Java"]["count"] == 1
    assert langs["Java"]["percentage"] == 20.0

    # Verdicts: 2 OK, 2 rejected (WA, TLE), 1 TESTING (pending)
    verdicts = stats["verdicts"]
    assert verdicts["accepted"] == 2
    assert verdicts["rejected"] == 2
    assert verdicts["acceptedPercentage"] == 50.0
    assert verdicts["rejectedPercentage"] == 50.0
    assert verdicts["byVerdict"]["OK"] == 2
    assert verdicts["byVerdict"]["WRONG_ANSWER"] == 1
    assert verdicts["byVerdict"]["TIME_LIMIT_EXCEEDED"] == 1
    assert verdicts["byVerdict"]["TESTING"] == 1


def test_combined_standings_and_submissions() -> None:
    standings = {
        "result": {
            "problems": [{"index": "A", "name": "Sum"}],
            "rows": [{"problemResults": [{"points": 1, "rejectedAttemptCount": 0}]}],
        }
    }
    submissions = [
        {"id": 1, "problemIndex": "A", "programmingLanguage": "Python", "verdict": "OK", "teamHandle": "t1"},
    ]

    stats = calculate_contest_metrics(standings, submissions)

    assert stats["totalTeams"] == 1
    assert stats["problemsSolved"] == 1
    assert stats["totalSubmissions"] == 1
    assert stats["verdicts"]["accepted"] == 1
    assert stats["verdicts"]["acceptedPercentage"] == 100.0
    assert stats["languages"]["Python"]["count"] == 1
    assert stats["languages"]["Python"]["percentage"] == 100.0
    assert stats["problems"][0]["solveRate"] == 100.0


def test_contest_highlights_use_standings_and_submissions() -> None:
    standings = {
        "result": {
            "contest": {"durationSeconds": 16_200, "startTimeSeconds": 1_800_000_000},
            "problems": [{"index": "A"}, {"index": "B"}, {"index": "C"}],
            "rows": [
                {
                    "party": {"members": [{"handle": "one"}, {"handle": "two"}]},
                    "problemResults": [{"points": 1}, {"points": 1}, {"points": 0}],
                },
                {
                    "party": {"members": [{"handle": "ONE"}, {"handle": "three"}]},
                    "problemResults": [{"points": 0}, {"points": 0}, {"points": 0}],
                },
            ],
        }
    }
    submissions = [
        {"id": 7, "problemIndex": "C", "verdict": "SUBMITTED", "passedTestCount": 90},
        {"id": 6, "problemIndex": "B", "verdict": "TESTING", "passedTestCount": 100},
        {"id": 5, "problemIndex": "A", "verdict": "COMPILATION_ERROR", "passedTestCount": 0},
        {"id": 4, "problemIndex": "A", "verdict": "WRONG_ANSWER", "passedTestCount": 48},
        {"id": 3, "problemIndex": "A", "verdict": "WRONG_ANSWER", "passedTestCount": 0},
        {
            "id": 2, "problemIndex": "A", "verdict": "OK", "relativeTimeSeconds": 30,
            "teamName": "Вторая команда", "programmingLanguage": "Python", "passedTestCount": 80,
        },
        {
            "id": 1, "problemIndex": "B", "verdict": "OK", "relativeTimeSeconds": 30,
            "teamName": "Первая команда", "programmingLanguage": "Python", "passedTestCount": 50,
        },
    ]

    stats = calculate_contest_metrics(standings, submissions)

    assert stats["totalParticipants"] == 3
    assert stats["totalTeams"] == 2
    assert stats["contestDurationSeconds"] == 16_200
    assert stats["contestStartTimeSeconds"] == 1_800_000_000
    assert stats["firstAccepted"] == {"problemIndex": "B", "teamName": "Первая команда"}
    assert stats["maxFailedTest"] == 49
    assert stats["mostPopularProblem"]["index"] == "A"
    assert stats["mostPopularProblem"]["totalSubmissions"] == 4
    assert stats["mostPopularProblem"]["solveRate"] == 50.0
    assert stats["highestAcceptanceProblem"]["index"] == "B"
    assert stats["highestAcceptanceProblem"]["submissionAcceptRate"] == 100.0
    assert stats["verdicts"]["acceptedPercentage"] == 40.0
    assert stats["topLanguage"] == {"name": "Python", "count": 2, "percentage": 100.0}


def test_pending_submissions_have_no_acceptance_leader_or_failed_test() -> None:
    stats = calculate_contest_metrics(
        {"result": {"rows": [], "problems": [{"index": "A"}, {"index": "B"}]}},
        [{"id": 1, "problemIndex": "B", "verdict": "TESTING", "passedTestCount": 0}],
    )

    assert stats["totalParticipants"] == 0
    assert stats["mostPopularProblem"]["index"] == "B"
    assert stats["highestAcceptanceProblem"] is None
    assert stats["maxFailedTest"] is None
    assert stats["firstAccepted"] is None

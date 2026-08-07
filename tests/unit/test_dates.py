"""
Tests unitaires du filtrage des compétitions par date.
"""
from datetime import datetime
from unittest.mock import patch

import server


class TestIsCompetitionUpcoming:
    """is_competition_upcoming ne dépend que de datetime.now() — on le mocke."""

    @patch("server.datetime")
    def test_future_competition_is_upcoming(self, mock_datetime):
        mock_datetime.now.return_value = datetime(2026, 1, 1, 12, 0, 0)
        mock_datetime.strptime = datetime.strptime

        competition = {"name": "X", "date": "2026-06-01 10:00:00", "numberOfPlaces": "10"}
        assert server.is_competition_upcoming(competition) is True

    @patch("server.datetime")
    def test_past_competition_is_not_upcoming(self, mock_datetime):
        mock_datetime.now.return_value = datetime(2026, 1, 1, 12, 0, 0)
        mock_datetime.strptime = datetime.strptime

        competition = {"name": "X", "date": "2020-03-27 10:00:00", "numberOfPlaces": "10"}
        assert server.is_competition_upcoming(competition) is False


class TestGetUpcomingCompetitions:
    """get_upcoming_competitions lit la globale competitions — on la mocke."""

    @patch("server.is_competition_upcoming")
    @patch("server.competitions", new_callable=list)
    def test_only_upcoming_competitions_are_returned(
        self, mock_competitions, mock_is_upcoming
    ):
        future = {"name": "Future Comp", "date": "2050-01-01 10:00:00", "numberOfPlaces": "25"}
        past = {"name": "Past Comp", "date": "2000-01-01 10:00:00", "numberOfPlaces": "25"}
        full = {"name": "Full Comp", "date": "2050-02-01 10:00:00", "numberOfPlaces": "0"}
        mock_competitions.extend([future, past, full])

        # On mocke le filtre date pour ne tester que la logique de filtrage
        mock_is_upcoming.side_effect = lambda competition: competition["name"] != "Past Comp"

        upcoming = server.get_upcoming_competitions()
        names = [competition["name"] for competition in upcoming]

        assert names == ["Future Comp", "Full Comp"]
        assert mock_is_upcoming.call_count == 3

    @patch("server.competitions", new=[])
    def test_returns_empty_list_when_no_competitions(self):
        assert server.get_upcoming_competitions() == []

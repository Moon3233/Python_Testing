"""
Tests unitaires des fonctions utilitaires (clubs, compteur de réservations).

Les listes / dictionnaires globaux sont mockés : aucun fichier JSON ni
fixture d'intégration n'est sollicité.
"""
from unittest.mock import patch

import server


class TestGetClubByEmail:
    """get_club_by_email lit la globale clubs — on la remplace par un mock."""

    @patch(
        "server.clubs",
        new=[
            {"name": "Mock Club", "email": "mock@test.com", "points": "10"},
            {"name": "Other Club", "email": "other@test.com", "points": "5"},
        ],
    )
    def test_returns_club_for_known_email(self):
        club = server.get_club_by_email("mock@test.com")
        assert club is not None
        assert club["name"] == "Mock Club"

    @patch(
        "server.clubs",
        new=[{"name": "Mock Club", "email": "mock@test.com", "points": "10"}],
    )
    def test_returns_none_for_unknown_email(self):
        assert server.get_club_by_email("unknown@nowhere.com") is None


class TestBookingCounter:
    """
    get_places_already_booked / record_purchase manipulent
    club_competition_bookings — on injecte un dict isolé.
    """

    @patch("server.club_competition_bookings", new_callable=dict)
    def test_no_booking_returns_zero(self, mock_bookings):
        club = {"name": "Club A", "email": "a@test.com", "points": "10"}
        competition = {"name": "Comp X", "date": "2050-01-01 10:00:00", "numberOfPlaces": "20"}

        assert server.get_places_already_booked(club, competition) == 0
        assert mock_bookings == {}

    @patch("server.club_competition_bookings", new_callable=dict)
    def test_record_purchase_accumulates(self, mock_bookings):
        club = {"name": "Club A", "email": "a@test.com", "points": "10"}
        competition = {"name": "Comp X", "date": "2050-01-01 10:00:00", "numberOfPlaces": "20"}

        server.record_purchase(club, competition, 3)
        server.record_purchase(club, competition, 2)

        assert server.get_places_already_booked(club, competition) == 5
        assert mock_bookings[("Club A", "Comp X")] == 5

    @patch("server.club_competition_bookings", new_callable=dict)
    def test_counter_is_isolated_per_club_and_competition(self, mock_bookings):
        club_a = {"name": "Club A", "email": "a@test.com", "points": "10"}
        club_b = {"name": "Club B", "email": "b@test.com", "points": "10"}
        competition = {"name": "Comp X", "date": "2050-01-01 10:00:00", "numberOfPlaces": "20"}

        server.record_purchase(club_a, competition, 4)

        assert server.get_places_already_booked(club_a, competition) == 4
        assert server.get_places_already_booked(club_b, competition) == 0
        assert ("Club B", "Comp X") not in mock_bookings

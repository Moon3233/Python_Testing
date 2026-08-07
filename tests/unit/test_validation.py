"""
Tests unitaires de la validation métier des réservations (validate_purchase).

Principe : on teste UNIQUEMENT validate_purchase.
Ses collaborateurs (is_competition_upcoming, get_places_already_booked)
sont mockés pour contrôler chaque branche sans dépendre de l'horloge,
des JSON ni de l'état global des réservations.
"""
from unittest.mock import patch

import server


def _club(points="15", name="Club A", email="a@test.com"):
    return {"name": name, "email": email, "points": points}


def _competition(places="25", name="Comp X", date="2050-01-01 10:00:00"):
    return {"name": name, "date": date, "numberOfPlaces": places}


class TestValidatePurchaseHappyPath:
    @patch("server.get_places_already_booked", return_value=0)
    @patch("server.is_competition_upcoming", return_value=True)
    def test_valid_purchase_returns_none(self, mock_upcoming, mock_booked):
        assert server.validate_purchase(_club(), _competition(), 5) is None
        mock_upcoming.assert_called_once()
        mock_booked.assert_called_once()


class TestValidatePurchaseSadPath:
    @patch("server.get_places_already_booked", return_value=0)
    @patch("server.is_competition_upcoming", return_value=True)
    def test_zero_places_is_rejected(self, mock_upcoming, mock_booked):
        error = server.validate_purchase(_club(), _competition(), 0)
        assert error == "Number of places must be at least 1."
        # Rejeté avant même de consulter la date / le compteur
        mock_upcoming.assert_not_called()
        mock_booked.assert_not_called()

    @patch("server.get_places_already_booked", return_value=0)
    @patch("server.is_competition_upcoming", return_value=True)
    def test_negative_places_is_rejected(self, mock_upcoming, mock_booked):
        error = server.validate_purchase(_club(), _competition(), -3)
        assert error == "Number of places must be at least 1."

    @patch("server.get_places_already_booked", return_value=0)
    @patch("server.is_competition_upcoming", return_value=False)
    def test_past_competition_is_rejected(self, mock_upcoming, mock_booked):
        error = server.validate_purchase(_club(), _competition(), 2)
        assert error == "This competition has already taken place."
        mock_upcoming.assert_called_once()
        mock_booked.assert_not_called()

    @patch("server.get_places_already_booked", return_value=0)
    @patch("server.is_competition_upcoming", return_value=True)
    def test_more_than_twelve_places_is_rejected(self, mock_upcoming, mock_booked):
        error = server.validate_purchase(_club(), _competition(), 13)
        assert "Cannot book more than 12" in error

    @patch("server.get_places_already_booked", return_value=0)
    @patch("server.is_competition_upcoming", return_value=True)
    def test_full_competition_is_rejected(self, mock_upcoming, mock_booked):
        error = server.validate_purchase(_club(), _competition(places="0"), 1)
        assert error == "Competition is full."

    @patch("server.get_places_already_booked", return_value=0)
    @patch("server.is_competition_upcoming", return_value=True)
    def test_not_enough_places_is_rejected(self, mock_upcoming, mock_booked):
        error = server.validate_purchase(_club(), _competition(places="3"), 5)
        assert "Not enough places available" in error

    @patch("server.get_places_already_booked", return_value=0)
    @patch("server.is_competition_upcoming", return_value=True)
    def test_not_enough_points_is_rejected(self, mock_upcoming, mock_booked):
        error = server.validate_purchase(_club(points="4"), _competition(), 6)
        assert error == "Not enough points available."


class TestValidatePurchaseCumulativeLimit:
    """
    Le plafond cumulé est testé en mockant get_places_already_booked :
    on ne touche jamais au vrai dictionnaire club_competition_bookings.
    """

    @patch("server.get_places_already_booked", return_value=8)
    @patch("server.is_competition_upcoming", return_value=True)
    def test_cumulative_over_twelve_is_rejected(self, mock_upcoming, mock_booked):
        error = server.validate_purchase(_club(), _competition(), 5)
        assert "you can only book 4 more" in error
        mock_booked.assert_called_once()

    @patch("server.get_places_already_booked", return_value=12)
    @patch("server.is_competition_upcoming", return_value=True)
    def test_no_more_places_allowed_when_limit_reached(self, mock_upcoming, mock_booked):
        error = server.validate_purchase(_club(), _competition(), 1)
        assert "Cannot book more than 12 places per competition for your club" in error

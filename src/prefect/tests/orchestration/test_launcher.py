"""QualiCharge prefect orchestration tests: launcher.

Launcher: launch a set of indicators.
"""

import json
from datetime import datetime, timedelta, timezone
from unittest.mock import Mock, patch

import pytest
from prefect.states import Completed, Failed

from orchestration.launcher import launch


def test_launch_with_parameters():
    """Test the `launch` function."""
    EXPECTED_LEN = 4
    EXPECTED_VALID_RESULTS = 2
    deployments = [
        {
            "flow": "i1/i1-daily",
            "parameters": {
                "persist": False,
                "environment": "development",
            },
        },
        {
            "flow": "i4/i4-daily",
            "parameters": {
                "persist": False,
                "environment": "development",
            },
        },
        {
            "flow": "i1/i1-daily",
            "parameters": {
                "persist": False,
                "environment": "test",
            },
        },
        {
            "flow": "i4/i4-daily",
            "parameters": {
                "persist": False,
                "environment": "test",
            },
        },
    ]
    start = datetime.now(timezone.utc)
    end = start + timedelta(seconds=10)

    with patch("orchestration.launcher.run_deployment") as mock_run:

        mock_run.side_effect = [
            Mock(state=Completed(), start_time=start, end_time=end),
            Mock(state=Completed(), start_time=start, end_time=end),
            Mock(state=Failed(), start_time=start, end_time=end),
            Mock(state=Failed(), start_time=start, end_time=end),
        ]

        result = launch(
            "test",
            json.dumps(deployments),
            create_artifact=False,
        )

    assert len(result) == EXPECTED_LEN
    assert result["resultat"].sum() == EXPECTED_VALID_RESULTS
    assert result["resultat"].tolist() == [True, True, False, False]
    assert result["début"].eq(start).all()
    assert result["fin"].eq(end).all()
    assert result["erreur"].isna().all()
    assert mock_run.call_count == EXPECTED_LEN


def test_launch_with_exception():
    """Test that an exception does not interrupt the batch."""
    EXPECTED_LEN = 2
    deployments = [
        {"flow": "i1/i1-daily"},
        {"flow": "i4/i4-daily"},
    ]

    start = datetime.now(timezone.utc)
    end = start + timedelta(seconds=10)

    with (
        patch("orchestration.launcher.run_deployment") as mock_run,
        patch("orchestration.launcher.create_markdown_artifact") as mock_artifact,
    ):
        mock_run.side_effect = [
            ValueError("Unexpected parameter"),
            Mock(state=Completed(), start_time=start, end_time=end),
        ]

        with pytest.raises(
            RuntimeError,
            match="Failure: 0, i1/i1-daily: Unexpected parameter",
        ):
            launch("test", json.dumps(deployments))

    assert mock_run.call_count == EXPECTED_LEN
    mock_artifact.assert_called_once()

    markdown = mock_artifact.call_args.kwargs["markdown"]

    assert "i1/i1-daily" in markdown
    assert "i4/i4-daily" in markdown
    assert "Unexpected parameter" in markdown

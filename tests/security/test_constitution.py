from copy import deepcopy
from pathlib import Path

import pytest
import yaml

from shared.config.constitution import Constitution
from shared.config.exceptions import (
    ConstitutionFileError,
    ConstitutionValidationError,
)


REAL_CONSTITUTION = Path(
    "config/constitution/constitution.yaml"
)


def load_real_constitution() -> dict:
    with REAL_CONSTITUTION.open(
        "r",
        encoding="utf-8",
    ) as file:
        return yaml.safe_load(file)


def write_constitution(
    tmp_path: Path,
    data: dict,
) -> Path:
    path = tmp_path / "constitution.yaml"

    with path.open(
        "w",
        encoding="utf-8",
    ) as file:
        yaml.safe_dump(
            data,
            file,
            sort_keys=False,
        )

    return path


def test_real_constitution_is_valid() -> None:
    constitution = Constitution()

    assert constitution.data["system"]["name"] == "Crypto Brain"


@pytest.mark.parametrize(
    "invalid_percent",
    [
        1.01,
        2.0,
        5.0,
    ],
)
def test_rejects_trailing_stop_above_one_percent(
    tmp_path: Path,
    invalid_percent: float,
) -> None:
    data = deepcopy(load_real_constitution())

    data["position_protection"]["hard_trailing_exit"][
        "maximum_percent"
    ] = invalid_percent

    path = write_constitution(
        tmp_path,
        data,
    )

    with pytest.raises(
        ConstitutionValidationError
    ):
        Constitution(path)


def test_rejects_negative_trailing_stop(
    tmp_path: Path,
) -> None:
    data = deepcopy(load_real_constitution())

    data["position_protection"]["hard_trailing_exit"][
        "default_percent"
    ] = -1.0

    path = write_constitution(
        tmp_path,
        data,
    )

    with pytest.raises(
        ConstitutionValidationError
    ):
        Constitution(path)


def test_rejects_first_lower_tick_exit(
    tmp_path: Path,
) -> None:
    data = deepcopy(load_real_constitution())

    data["position_protection"]["peak_watch"][
        "first_lower_tick_means_exit"
    ] = True

    path = write_constitution(
        tmp_path,
        data,
    )

    with pytest.raises(
        ConstitutionValidationError
    ):
        Constitution(path)


def test_rejects_ai_trailing_override(
    tmp_path: Path,
) -> None:
    data = deepcopy(load_real_constitution())

    data["position_protection"]["hard_trailing_exit"][
        "ai_override_allowed"
    ] = True

    path = write_constitution(
        tmp_path,
        data,
    )

    with pytest.raises(
        ConstitutionValidationError
    ):
        Constitution(path)


def test_rejects_duplicate_exit_orders(
    tmp_path: Path,
) -> None:
    data = deepcopy(load_real_constitution())

    data["exit_coordination"][
        "duplicate_exit_orders_allowed"
    ] = True

    path = write_constitution(
        tmp_path,
        data,
    )

    with pytest.raises(
        ConstitutionValidationError
    ):
        Constitution(path)


def test_rejects_withdrawal_permission(
    tmp_path: Path,
) -> None:
    data = deepcopy(load_real_constitution())

    data["trading"]["withdrawals_allowed"] = True

    path = write_constitution(
        tmp_path,
        data,
    )

    with pytest.raises(
        ConstitutionValidationError
    ):
        Constitution(path)


def test_rejects_malformed_yaml(
    tmp_path: Path,
) -> None:
    path = tmp_path / "constitution.yaml"

    path.write_text(
        "position_protection: [broken",
        encoding="utf-8",
    )

    with pytest.raises(
        ConstitutionFileError
    ):
        Constitution(path)
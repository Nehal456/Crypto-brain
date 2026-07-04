from pathlib import Path
from typing import Any

import yaml

from shared.config.exceptions import (
    ConstitutionFileError,
    ConstitutionValidationError,
)


DEFAULT_CONSTITUTION_PATH = Path(
    "config/constitution/constitution.yaml"
)


class Constitution:
    """Load and validate Crypto Brain's immutable safety constitution."""

    MAX_TRAILING_STOP_PERCENT = 1.0

    REQUIRED_POSITION_STATES = (
        "OPEN",
        "EXIT_SIGNALLED",
        "EXIT_PENDING",
        "PARTIALLY_FILLED",
        "CLOSED",
    )

    def __init__(
        self,
        path: Path = DEFAULT_CONSTITUTION_PATH,
    ) -> None:
        self.path = path
        self.data = self._load()
        self.validate()

    def _load(self) -> dict[str, Any]:
        """Load the constitution YAML file."""

        if not self.path.exists():
            raise ConstitutionFileError(
                f"Constitution file not found: {self.path}"
            )

        try:
            with self.path.open("r", encoding="utf-8") as file:
                data = yaml.safe_load(file)

        except yaml.YAMLError as exc:
            raise ConstitutionFileError(
                "Constitution contains malformed YAML."
            ) from exc

        except OSError as exc:
            raise ConstitutionFileError(
                f"Unable to read constitution: {self.path}"
            ) from exc

        if not isinstance(data, dict):
            raise ConstitutionFileError(
                "Constitution root must be a YAML mapping."
            )

        return data

    def _get(self, *keys: str) -> Any:
        """Retrieve a required constitutional value."""

        value: Any = self.data

        for key in keys:
            if not isinstance(value, dict) or key not in value:
                path = ".".join(keys)

                raise ConstitutionValidationError(
                    f"Missing constitutional rule: {path}"
                )

            value = value[key]

        return value

    def validate(self) -> None:
        """Validate every immutable Crypto Brain safety law."""

        self._validate_trailing_stop()
        self._validate_peak_watch()
        self._validate_exit_coordination()
        self._validate_execution_boundaries()
        self._validate_self_update()
        self._validate_failure_policy()

    def _validate_trailing_stop(self) -> None:
        """Validate the constitutional 1% hard trailing rule."""

        default_percent = self._get(
            "position_protection",
            "hard_trailing_exit",
            "default_percent",
        )

        maximum_percent = self._get(
            "position_protection",
            "hard_trailing_exit",
            "maximum_percent",
        )

        if isinstance(default_percent, bool) or not isinstance(
            default_percent,
            (int, float),
        ):
            raise ConstitutionValidationError(
                "Trailing stop default must be numeric."
            )

        if isinstance(maximum_percent, bool) or not isinstance(
            maximum_percent,
            (int, float),
        ):
            raise ConstitutionValidationError(
                "Trailing stop maximum must be numeric."
            )

        if default_percent <= 0:
            raise ConstitutionValidationError(
                "Trailing stop default must be greater than zero."
            )

        if maximum_percent != self.MAX_TRAILING_STOP_PERCENT:
            raise ConstitutionValidationError(
                "Constitution requires maximum trailing stop "
                "to equal exactly 1.0%."
            )

        if default_percent > maximum_percent:
            raise ConstitutionValidationError(
                "Trailing stop default cannot exceed 1.0%."
            )

        if self._get(
            "position_protection",
            "hard_trailing_exit",
            "widening_allowed",
        ) is not False:
            raise ConstitutionValidationError(
                "Trailing stop widening must remain forbidden."
            )

        if self._get(
            "position_protection",
            "hard_trailing_exit",
            "ai_override_allowed",
        ) is not False:
            raise ConstitutionValidationError(
                "AI cannot override the hard trailing exit."
            )

        if self._get(
            "position_protection",
            "hard_trailing_exit",
            "guardian_override_allowed",
        ) is not False:
            raise ConstitutionValidationError(
                "Guardian cannot override the hard trailing exit."
            )

    def _validate_peak_watch(self) -> None:
        """Validate peak-watch reasoning laws."""

        if self._get(
            "position_protection",
            "peak_watch",
            "first_lower_tick_means_exit",
        ) is not False:
            raise ConstitutionValidationError(
                "The first lower tick cannot automatically exit a position."
            )

        if self._get(
            "position_protection",
            "peak_watch",
            "first_lower_tick_action",
        ) != "ENTER_PEAK_WATCH":
            raise ConstitutionValidationError(
                "The first lower tick must enter PEAK_WATCH."
            )

        if self._get(
            "position_protection",
            "peak_watch",
            "reversal_confirmation_required",
        ) is not True:
            raise ConstitutionValidationError(
                "Peak reversal confirmation must remain required."
            )

    def _validate_exit_coordination(self) -> None:
        """Validate first-valid-exit-wins behavior."""

        if self._get(
            "exit_coordination",
            "first_valid_exit_wins",
        ) is not True:
            raise ConstitutionValidationError(
                "First valid exit must win."
            )

        if self._get(
            "exit_coordination",
            "duplicate_exit_orders_allowed",
        ) is not False:
            raise ConstitutionValidationError(
                "Duplicate exit orders must remain forbidden."
            )

        states = self._get(
            "exit_coordination",
            "position_states",
        )

        if not isinstance(states, list):
            raise ConstitutionValidationError(
                "Position states must be a YAML list."
            )

        if tuple(states) != self.REQUIRED_POSITION_STATES:
            raise ConstitutionValidationError(
                "Position state order violates the constitution."
            )

    def _validate_execution_boundaries(self) -> None:
        """Validate execution and AI security boundaries."""

        if self._get(
            "trading",
            "withdrawals_allowed",
        ) is not False:
            raise ConstitutionValidationError(
                "Exchange withdrawals must remain forbidden."
            )

        if self._get(
            "risk",
            "risk_engine_bypass",
            "allowed",
        ) is not False:
            raise ConstitutionValidationError(
                "Risk engine bypass must remain forbidden."
            )

        if self._get(
            "ai",
            "direct_exchange_access",
            "allowed",
        ) is not False:
            raise ConstitutionValidationError(
                "AI cannot access exchanges directly."
            )

        if self._get(
            "ai",
            "direct_order_execution",
            "allowed",
        ) is not False:
            raise ConstitutionValidationError(
                "AI cannot execute orders directly."
            )

        if self._get(
            "ai",
            "self_modify_constitution",
            "allowed",
        ) is not False:
            raise ConstitutionValidationError(
                "AI cannot modify the system constitution."
            )

        if self._get(
            "ai",
            "self_promote_model",
            "allowed",
        ) is not False:
            raise ConstitutionValidationError(
                "AI cannot promote its own model."
            )

    def _validate_self_update(self) -> None:
        """Validate safe self-update requirements."""

        if self._get(
            "self_update",
            "direct_production_update",
            "allowed",
        ) is not False:
            raise ConstitutionValidationError(
                "Direct production self-update must remain forbidden."
            )

        required_safety_steps = (
            "testing_required",
            "replay_required",
            "sandbox_required",
            "canary_required",
            "rollback_required",
        )

        for safety_step in required_safety_steps:
            if self._get(
                "self_update",
                safety_step,
            ) is not True:
                raise ConstitutionValidationError(
                    f"Self-update safety step disabled: {safety_step}"
                )

        if self._get(
            "self_update",
            "owner_approval_for_live_promotion",
            "required",
        ) is not True:
            raise ConstitutionValidationError(
                "Owner approval for live promotion must remain required."
            )

    def _validate_failure_policy(self) -> None:
        """Validate fail-safe behavior."""

        if self._get(
            "failure_policy",
            "fail_open",
            "allowed",
        ) is not False:
            raise ConstitutionValidationError(
                "Crypto Brain cannot fail open."
            )

        if self._get(
            "failure_policy",
            "default_action",
        ) != "PAUSE_AND_PROTECT":
            raise ConstitutionValidationError(
                "Default failure action must be PAUSE_AND_PROTECT."
            )

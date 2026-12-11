from datetime import UTC
from datetime import datetime
from pathlib import Path

import pytest
from pydantic import ValidationError

from nudb_config import settings
from nudb_config.pydantic.load import load_pydantic_settings


def test_set_option() -> None:
    settings.options["warn_unsafe_derive"] = False
    settings.options.warn_unsafe_derive = False
    assert not settings.options.warn_unsafe_derive


@pytest.mark.parametrize("field", ["paths_max_period_date", "paths_max_creation_date"])
def test_set_path_date_limit(field: str) -> None:
    options = load_pydantic_settings().options
    assert options[field] is None

    cutoff = datetime(2026, 1, 1, tzinfo=UTC)
    options[field] = cutoff
    with pytest.raises(ValidationError, match=field):
        options[field] = "invalid date"
    assert options[field] == cutoff


def test_merge_path_date_limits(tmp_path: Path) -> None:
    (tmp_path / "options.toml").write_text(
        "[options]\npaths_max_period_date = 2026-01-01T00:00:00Z\n"
        'paths_max_creation_date = "2026-02-01T00:00:00Z"\n',
        encoding="utf-8",
    )
    config = load_pydantic_settings().merge_tomls(tmp_path)
    assert config.options.paths_max_period_date == datetime(2026, 1, 1, tzinfo=UTC)
    assert config.options.paths_max_creation_date == datetime(2026, 2, 1, tzinfo=UTC)

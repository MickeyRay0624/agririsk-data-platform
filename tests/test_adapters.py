import json
from decimal import Decimal
from io import BytesIO

import pytest
from pydantic import ValidationError
from pypdf import PdfWriter

from agririsk.adapters.llm import validate_candidate_json
from agririsk.adapters.pcic_pdf import ParsedReport, ReportPage, extract_pages
from agririsk.adapters.power import normalize_verified_series
from agririsk.adapters.psa import load_prepared_csv
from agririsk.domain.schemas import DataStatus


def test_prepared_csv_preserves_zero_and_missing(tmp_path, bundle):
    path = tmp_path / "prepared.csv"
    path.write_text(
        "location_id,admin_level,crop,ecosystem,year,period_complete,production_t,harvested_area_ha\n"
        "demo-isabela,province,palay,total,2023,true,0,100000\n"
        "demo-isabela,province,palay,total,2022,true,,100000\n"
    )
    observations = load_prepared_csv(path, bundle.records.sources[0])
    assert observations[0].value == Decimal(0)
    assert observations[2].value is None
    assert observations[2].data_status == DataStatus.MISSING


def test_weather_sentinel_is_missing_not_negative_rain():
    rows = normalize_verified_series(
        {"20200101": -999, "20200102": 0},
        {"20200101": 26, "20200102": 27},
        precipitation_unit="mm/day",
        temperature_unit="degC",
        missing_value=Decimal(-999),
    )
    assert rows[0].precipitation_mm is None
    assert rows[1].precipitation_mm == Decimal(0)


def test_pdf_page_bound_is_enforced():
    writer = PdfWriter()
    writer.add_blank_page(width=100, height=100)
    writer.add_blank_page(width=100, height=100)
    output = BytesIO()
    writer.write(output)
    with pytest.raises(ValueError, match="page count"):
        extract_pages(output.getvalue(), max_pages=1)
    assert len(extract_pages(output.getvalue()).pages) == 2


def test_untrusted_candidate_must_match_schema_and_page_evidence(bundle):
    candidate = bundle.records.candidates[0]
    report = ParsedReport("fixture", (ReportPage(1, candidate.evidence_excerpt, "fixture"),))
    valid = json.dumps([candidate.model_dump(mode="json")])
    assert validate_candidate_json(valid, report, candidate.source_id)[0] == candidate
    invented = candidate.model_dump(mode="json") | {"approve_loan": True}
    with pytest.raises(ValidationError):
        validate_candidate_json(json.dumps([invented]), report, candidate.source_id)
    wrong_page = candidate.model_dump(mode="json") | {"source_page": 2}
    with pytest.raises(ValueError, match="unknown"):
        validate_candidate_json(json.dumps([wrong_page]), report, candidate.source_id)

from pathlib import Path

from openpyxl import load_workbook

from build_raw_collection_form import SHEETS

ROOT = Path(__file__).resolve().parents[1]
ORIGINAL = ROOT / "templates" / "RAW_COLLECTION_FORM.xlsx"
VERIFIED = ROOT / "validation" / "RAW_COLLECTION_FORM_recalc_verify.xlsx" / "RAW_COLLECTION_FORM.XLSX"
GUIDE = ROOT / "docs" / "RAW_COLLECTION_GUIDE.md"
ERROR_VALUES = {"#VALUE!", "#DIV/0!", "#REF!", "#NAME?", "#N/A", "#NUM!", "#NULL!"}


def main() -> None:
    formulas = load_workbook(ORIGINAL, data_only=False)
    cached = load_workbook(VERIFIED, data_only=True)
    expected_sheets = ["START_HERE", *SHEETS.keys(), "field_dictionary", "lists"]
    assert formulas.sheetnames == expected_sheets, formulas.sheetnames
    assert formulas["lists"].sheet_state == "hidden"
    assert formulas.calculation.calcMode == "auto"

    formula_count = 0
    for ws in formulas:
        for row in ws.iter_rows():
            for cell in row:
                assert cell.value not in {"TBD", "Pending", "Manual calculation required"}, (ws.title, cell.coordinate)
                if isinstance(cell.value, str) and cell.value.startswith("="):
                    formula_count += 1
    assert formula_count == 155, formula_count

    for sheet_name, spec in SHEETS.items():
        ws = formulas[sheet_name]
        assert ws["A2"].value is not None, sheet_name
        assert ws.cell(2, len(spec["fields"]) + 1).value == "EXAMPLE", sheet_name
        for row in range(3, 33):
            assert ws.cell(row, len(spec["fields"]) + 1).value == "INPUT", (sheet_name, row)

    assert [formulas["race_labels"].cell(1, i).value for i in range(1, 6)] == ["race_id", "event_type", "date", "net_time_sec", "distance_km"]
    assert [formulas["activity_laps"].cell(1, i).value for i in range(1, 8)] == ["activity_id", "event_type", "date", "lap_index", "lap_time_sec", "lap_distance_km", "avg_hr"]

    for ws in cached:
        for row in ws.iter_rows():
            for cell in row:
                assert cell.value not in ERROR_VALUES, (ws.title, cell.coordinate, cell.value)

    checks = []
    expected = {
        "race_labels!F2": 5400 / 21.0975,
        "activity_laps!H2": 1000,
        "activity_laps!I2": 300,
        "session_plan!M2": 360,
        "course_rules!H2": None,
    }
    for location, expected_value in expected.items():
        sheet, cell = location.split("!")
        actual = cached[sheet.upper()][cell].value
        if expected_value is None:
            assert actual in (None, ""), (location, actual)
        else:
            assert actual is not None and abs(float(actual) - expected_value) < 1e-6, (location, actual, expected_value)
        checks.append((location, actual))

    for row in range(3, 33):
        assert cached["ACTIVITY_LAPS"][f"H{row}"].value in (None, ""), (row, cached["ACTIVITY_LAPS"][f"H{row}"].value)

    guide = GUIDE.read_text(encoding="utf-8")
    for line in guide.splitlines():
        if line.startswith("| `"):
            assert line.count("|") == 7, line
    for spec in SHEETS.values():
        for field in spec["fields"]:
            assert f"`{field}`" in guide, field
    dictionary_rows = 1 + sum(len(spec["fields"]) for spec in SHEETS.values())
    assert formulas["field_dictionary"].max_row == dictionary_rows + 1

    print("工作簿结构、最小代码字段、空白行、公式与字段指南全部通过。")
    for location, actual in checks:
        print(f"独立公式核对 {location} = {actual}")
    print(f"公式总数：{formula_count}；字段指南表结构有效。")


if __name__ == "__main__":
    main()

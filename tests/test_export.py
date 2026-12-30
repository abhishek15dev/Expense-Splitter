import csv
import io

from tests.test_expenses import expense, room  # noqa: F401  (room is a fixture)
from tests.test_groups import logged_in


def test_csv_lists_expenses_and_payments(room):  # noqa: F811
    a, b, _, url, ids = room
    a.post(url + "/expenses", json=expense(ids, "100") | {"description": "=1+1"})
    b.post(url + "/settlements", json={"from_id": ids[1], "to_id": ids[0], "amount": "33.33"})

    response = b.get(url + "/export.csv")
    assert response.status_code == 200
    assert "attachment" in response.headers["content-disposition"]
    header, first, second = csv.reader(io.StringIO(response.content.decode("utf-8-sig")))
    assert header[6] == "Amount (Rs)" and len(header) == 10
    assert first[1:3] == ["Expense", "'=1+1"]  # not run as a formula
    assert first[6:] == ["100.00", "33.34", "33.33", "33.33"]
    assert second[1] == "Payment" and second[6] == "33.33"


def test_outsiders_cannot_download(room):  # noqa: F811
    url = room[3]
    assert logged_in().get(url + "/export.csv").status_code == 404

"""Download a group's expenses and payments as a CSV file (opens in Excel or Sheets)."""
import csv
import io

from fastapi import APIRouter, Depends, Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_session
from app.expenses import IST, expenses_with_splits
from app.groups import member_group, members_of
from app.models import Group, Settlement

router = APIRouter(prefix="/api/groups/{group_id}")


def safe(text: str) -> str:
    """Spreadsheets run a cell starting with = + - or @ as a formula.
    A quote in front makes them show it as plain text."""
    return "'" + text if text.startswith(("=", "+", "-", "@", "\t", "\r")) else text


def rupees(paise: int) -> str:
    return f"{paise // 100}.{paise % 100:02d}"


def day(moment) -> str:
    return (moment + IST).date().isoformat()


@router.get("/export.csv")
def export_csv(group: Group = Depends(member_group), session: Session = Depends(get_session)):
    members = members_of(group.id, session)
    names = {u.id: safe(u.name) for u in members}
    expenses, splits = expenses_with_splits(group.id, session)
    payments = session.scalars(select(Settlement).where(Settlement.group_id == group.id))

    rows = []  # (when, cells)
    for e in expenses:
        shares = {s.user_id: rupees(s.share) for s in splits[e.id]}
        rows.append((e.created_at, [
            day(e.created_at), "Expense", safe(e.description), names[e.payer_id], "",
            e.split_type, rupees(e.amount), *[shares.get(u.id, "") for u in members],
        ]))
    for p in payments:
        rows.append((p.created_at, [
            day(p.created_at), "Payment", "", names[p.from_id], names[p.to_id],
            "", rupees(p.amount), *["" for _ in members],
        ]))

    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow([
        "Date", "Type", "Description", "Paid by", "Paid to", "Split", "Amount (Rs)",
        *[f"Share of {u.name} (@{u.username})" for u in members],
    ])
    writer.writerows(cells for _, cells in sorted(rows, key=lambda row: row[0]))

    # The invisible mark at the start (utf-8-sig) lets Excel read Hindi and other letters.
    return Response(
        out.getvalue().encode("utf-8-sig"),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="group-{group.id}-expenses.csv"'},
    )

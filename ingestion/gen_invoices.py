#!/usr/bin/env python3
"""Generate a small set of simple PDF invoices for stage upload."""

from __future__ import annotations

import argparse
import os
import random
from datetime import date, timedelta

from faker import Faker
from fpdf import FPDF

try:
    from ingestion.mvp_config import INVOICE_COUNT, INVOICE_DIR
except ImportError:
    from mvp_config import INVOICE_COUNT, INVOICE_DIR

fake = Faker()
Faker.seed(7)
random.seed(7)


class InvoicePdf(FPDF):
    def header(self) -> None:
        self.set_font("Helvetica", "B", 14)
        self.cell(0, 10, "AeroFreight Invoice", new_x="LMARGIN", new_y="NEXT", align="C")

    def footer(self) -> None:
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.cell(0, 10, f"Page {self.page_no()}", align="C")


def make_invoice(path: str) -> None:
    vendor = fake.company()
    currency = random.choice(["USD", "EUR", "GBP"])
    subtotal = round(random.uniform(80, 900), 2)
    tax = round(subtotal * random.uniform(0.05, 0.12), 2)
    total = round(subtotal + tax, 2)
    weight = round(random.uniform(0.5, 45), 2)
    ship = date.today() - timedelta(days=random.randint(0, 30))

    pdf = InvoicePdf()
    pdf.add_page()
    pdf.set_font("Helvetica", "", 11)
    pdf.cell(0, 8, f"Vendor: {vendor}", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 8, f"Shipment date: {ship.isoformat()}", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 8, f"Currency: {currency}", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(90, 8, "Description")
    pdf.cell(40, 8, "Qty", align="R")
    pdf.cell(40, 8, "Amount", align="R", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 11)
    for _ in range(random.randint(1, 3)):
        pdf.cell(90, 8, fake.catch_phrase()[:40])
        pdf.cell(40, 8, str(random.randint(1, 5)), align="R")
        pdf.cell(40, 8, f"{random.uniform(10, 200):.2f}", align="R", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 8, f"Subtotal: {subtotal:.2f} {currency}", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 8, f"Tax: {tax:.2f} {currency}", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 8, f"Total: {total:.2f} {currency}", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 8, f"Weight (kg): {weight}", new_x="LMARGIN", new_y="NEXT")
    pdf.output(path)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--count", type=int, default=INVOICE_COUNT)
    parser.add_argument("--out-dir", default=INVOICE_DIR)
    args = parser.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)
    for i in range(args.count):
        path = os.path.join(args.out_dir, f"invoice_{i+1:03d}.pdf")
        make_invoice(path)
    print(f"Wrote {args.count} PDFs under {args.out_dir}")


if __name__ == "__main__":
    main()

"""Self-check for your cleaned AirLoop file. Standard library only.

    python check_clean.py data/airloop_customers_clean.csv

It does not grade you. It tells you which rules your file still breaks, so you can look again.
"""
import csv
import datetime
import sys

CITIES = ['Ahmedabad', 'Bengaluru', 'Bhubaneswar', 'Chandigarh', 'Chennai', 'Delhi', 'Guwahati', 'Hyderabad', 'Indore', 'Jaipur', 'Kochi', 'Kolkata', 'Lucknow', 'Mumbai', 'Nagpur', 'Patna', 'Pune', 'Surat']
PLANS = ['Basic 50 Mbps', 'Standard 100 Mbps', 'Plus 200 Mbps', 'Max 500 Mbps']
CONTRACTS = ['Month-to-month', 'One year', 'Two year']
PAYMENTS = ['UPI AutoPay', 'Card AutoPay', 'Net banking', 'Cash']
NEEDED = ['customer_id', 'signup_date', 'city', 'region', 'plan', 'contract', 'payment_method', 'age_band', 'monthly_charges', 'total_charges', 'tenure_months', 'support_tickets_90d', 'outages_90d', 'speed_test_pct', 'late_payments_12m', 'churned', 'churn_date', 'churn_reason', 'last_updated']


def number(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def date(v):
    try:
        return datetime.date.fromisoformat(v)
    except (TypeError, ValueError):
        return None


def main(path):
    with open(path, newline='', encoding='utf-8-sig') as fh:
        rows = list(csv.DictReader(fh))
    cols = rows[0].keys() if rows else []
    missing = [c for c in NEEDED if c not in cols]
    results = []

    def rule(name, bad, hint):
        results.append((name, bad, hint))

    rule('All needed columns are present', len(missing), 'Missing: ' + ', '.join(missing) if missing else '')
    if missing:
        return report(results, rows)
    ids = [r['customer_id'] for r in rows]
    rule('No exact duplicate rows', len(rows) - len({tuple(r.values()) for r in rows}), 'Some rows are repeated word for word.')
    rule('Each customer_id appears once', len(ids) - len(set(ids)), 'Repeated IDs: keep the row with the newest last_updated.')
    rule('IDs have no spaces around them', sum(i != i.strip() for i in ids), 'Strip spaces from customer_id.')
    rule('signup_date is YYYY-MM-DD and real', sum(date(r['signup_date']) is None for r in rows), 'Convert every date format to ISO.')
    rule('city is one of the 18 standard names', sum(r['city'] not in CITIES for r in rows), 'Map variants like Bombay or BLR to one name.')
    rule('plan is a standard plan', sum(r['plan'] not in PLANS for r in rows), '')
    rule('contract is one of 3 labels', sum(r['contract'] not in CONTRACTS for r in rows), 'Map M2M, 12 months and similar to one label.')
    rule('payment_method is standard or blank', sum(r['payment_method'] not in PAYMENTS and r['payment_method'] != '' for r in rows), '')
    rule('churned is Yes or No', sum(r['churned'] not in ('Yes', 'No') for r in rows), 'Map Y, 1, TRUE and similar.')
    rule('monthly_charges is a number from 299 to 2,500 (or blank)',
         sum(not (r['monthly_charges'] == '' or (number(r['monthly_charges']) is not None and 299 <= number(r['monthly_charges']) <= 2500)) for r in rows),
         'Remove Rs/INR text; set impossible values to blank and log them.')
    rule('tenure_months is 0 to 120 (or blank)',
         sum(not (r['tenure_months'] == '' or (number(r['tenure_months']) is not None and 0 <= number(r['tenure_months']) <= 120)) for r in rows),
         'Negative and 999 tenures are impossible.')
    rule('speed_test_pct is 1 to 150 (or blank)',
         sum(not (r['speed_test_pct'] == '' or (number(r['speed_test_pct']) is not None and 1 <= number(r['speed_test_pct']) <= 150)) for r in rows), '')
    rule('support_tickets_90d is 0 to 60 (or blank)',
         sum(not (r['support_tickets_90d'] == '' or (number(r['support_tickets_90d']) is not None and 0 <= number(r['support_tickets_90d']) <= 60)) for r in rows), '')
    bad_dates = 0
    for r in rows:
        s, c = date(r['signup_date']), date(r['churn_date']) if r['churn_date'] else None
        if r['churn_date'] and (c is None or (s and c < s) or c > datetime.date(2026, 10, 31)):
            bad_dates += 1
    rule('churn_date (when present) is ISO, after signup and not in the future', bad_dates, '')
    report(results, rows)


def report(results, rows):
    print(f'Rows in your file: {len(rows):,}')
    fails = 0
    for name, bad, hint in results:
        ok = bad == 0
        fails += not ok
        print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else f'  ({bad:,} rows) ' + hint))
    if rows and 'customer_id' in rows[0]:
        print(f'Unique customers: {len({r["customer_id"].strip() for r in rows}):,} (the export covers 3,000 real customers)')
    print('All rules pass. Now write your cleaning log and summary.' if not fails else f'{fails} rule(s) to look at again.')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'data/airloop_customers_clean.csv')

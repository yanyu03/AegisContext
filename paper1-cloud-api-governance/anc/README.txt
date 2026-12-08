Aggregate billing data and reproduction

Run with Python 3:
    python recompute_billing.py billing-aggregates.csv

Each row is an aggregate. Each view groups the same eligible requests
by study day or input depth, or reports a subset for continuing session
S3. Summing different views together would count requests more than once.

The excluded_charge rows give aggregate charges from same-model,
same-client requests omitted by the outcome or output eligibility rule.
These charges are added only to the numerator in the corresponding
sensitivity check. The denominator sums the gateway-reported output
tokens of eligible requests. Day and session labels are relative.

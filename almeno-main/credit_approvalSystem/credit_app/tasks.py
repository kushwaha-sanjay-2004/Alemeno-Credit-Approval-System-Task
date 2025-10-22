from celery import shared_task
import pandas as pd
from .models import Customer, Loan
from django.db import transaction
import datetime

@shared_task
def ingest_initial_data():
    """
    Read customer_data.xlsx and loan_data.xlsx from project root and insert into DB.
    This runs as a background task (Celery).
    """
    try:
        cust_df = pd.read_excel(r"C:/Users/itsra/OneDrive/Documents/Desktop/sanjay project/credit_approvalSystem/customer_data.xlsx")
        loan_df = pd.read_excel(r"C:/Users/itsra/OneDrive/Documents/Desktop/sanjay project/credit_approvalSystem/loan_data.xlsx")

        with transaction.atomic():
            for _, row in cust_df.iterrows():
                # Columns expected: customer_id, first_name, last_name, phone_number, monthly_salary, approved_limit, current_debt
                monthly_salary = row.get('monthly_salary') if 'monthly_salary' in row else row.get('monthly_income') or row.get('monthlySalary')
                approved_limit = row.get('approved_limit', 0)
                Customer.objects.update_or_create(
                    customer_id=int(row['customer_id']),
                    defaults={
                        'first_name': str(row['first_name']),
                        'last_name': str(row['last_name']),
                        'phone_number': str(row['phone_number']),
                        'monthly_income': float(monthly_salary),
                        'approved_limit': float(approved_limit),
                        'current_debt': float(row.get('current_debt',0)),
                    }
                )

            for _, row in loan_df.iterrows():
                # expected columns: customer id, loan id, loan amount, tenure, interest rate, monthly repayment (emi), EMIs paid on time, start date, end date
                cust_id = int(row.get('customer id') or row.get('customer_id') or row.get('customerId'))
                # ensure customer exists
                try:
                    customer = Customer.objects.get(customer_id=cust_id)
                except Customer.DoesNotExist:
                    continue

                # parse dates safe
                def parse_date(v):
                    if pd.isna(v):
                        return None
                    try:
                        return pd.to_datetime(v).date()
                    except Exception:
                        return None

                Loan.objects.update_or_create(
                    loan_id=int(row.get('loan id') or row.get('loan_id') or 0),
                    defaults={
                        'customer': customer,
                        'loan_amount': float(row.get('loan amount') or row.get('loan_amount') or row.get('loanAmount') or 0),
                        'tenure': int(row.get('tenure') or 0),
                        'interest_rate': float(row.get('interest rate') or row.get('interest_rate') or 0),
                        'monthly_repayment': float(row.get('monthly repayment (emi)') or row.get('monthly_repayment') or 0),
                        'emis_paid_on_time': int(row.get('EMIs paid on time') or row.get('emis_paid_on_time') or 0),
                        'start_date': parse_date(row.get('start date') or row.get('start_date')),
                        'end_date': parse_date(row.get('end date') or row.get('end_date')),
                        'active': True,
                    }
                )
        return "Ingestion complete"
    except Exception as e:
        return f"Ingestion failed: {str(e)}"

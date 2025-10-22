from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .models import Customer, Loan
from .serializers import CustomerSerializer, LoanSerializer
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from django.shortcuts import get_object_or_404
from django.db import transaction

def round_to_nearest_lakh(value):
    return int(Decimal(value / 100000).quantize(0, rounding=ROUND_HALF_UP) * 100000)

def compound_monthly_payment(principal, annual_rate_percent, months):
    if months <= 0:
        return 0.0
    r = (annual_rate_percent / 100.0) / 12.0
    if r == 0:
        return principal / months
    numerator = principal * r * (1 + r) ** months
    denominator = (1 + r) ** months - 1
    return float(numerator / denominator)

def compute_credit_score(customer: Customer):
    loans = customer.loans.all()
    total_current_loan_amount = sum([l.loan_amount for l in loans if l.active])
    if total_current_loan_amount > customer.approved_limit:
        return 0

    total_loans = loans.count()
    ontime = 0
    total_emis = 0
    activity_current_year = 0
    approved_volume = 0
    current_year = date.today().year

    for l in loans:
        total_emis += max(1, l.tenure)
        ontime += l.emis_paid_on_time or 0
        approved_volume += (l.loan_amount or 0)
        if (l.start_date and l.start_date.year == current_year) or \
           (l.end_date and l.end_date.year == current_year):
            activity_current_year += 1

    punctuality_ratio = (ontime / total_emis) if total_emis > 0 else 1
    score = 50
    score += min(25, punctuality_ratio * 25)
    if total_loans <= 1:
        score += 10
    elif total_loans <= 3:
        score += 5
    score += min(5, activity_current_year)
    if customer.approved_limit > 0:
        ratio = approved_volume / customer.approved_limit
        score -= min(20, ratio * 20)
    return max(0, min(100, int(score)))

def correct_interest_by_slab(score, provided_rate):
    corrected = provided_rate
    if score > 50:
        return corrected
    elif 30 < score <= 50:
        return max(provided_rate, 12.0)
    elif 10 < score <= 30:
        return max(provided_rate, 16.0)
    else:
        return provided_rate

def get_eligibility(customer, loan_amount, interest_rate, tenure):
    current_emi_sum = sum([l.monthly_repayment for l in customer.loans.filter(active=True)])
    if current_emi_sum > 0.5 * customer.monthly_income:
        return {
            'approval': False,
            'message': 'Existing EMIs exceed 50% of monthly income',
            'monthly_installment': None,
            'corrected_interest_rate': interest_rate,
            'credit_score': None
        }

    score = compute_credit_score(customer)
    corrected = correct_interest_by_slab(score, interest_rate)

    approval = False
    if score > 50:
        approval = True
    elif 30 < score <= 50:
        approval = corrected >= 12
    elif 10 < score <= 30:
        approval = corrected >= 16

    monthly_installment = compound_monthly_payment(loan_amount, corrected, tenure)
    return {
        'approval': approval,
        'message': 'Eligible' if approval else 'Not eligible',
        'monthly_installment': monthly_installment,
        'corrected_interest_rate': corrected,
        'credit_score': score
    }

# ----------------------- DRF Views -----------------------
@api_view(['POST'])
def register(request):
    data = request.data
    required = ['first_name', 'last_name', 'age', 'monthly_income', 'phone_number']
    for k in required:
        if k not in data:
            return Response({'error': f'{k} is required'}, status=status.HTTP_400_BAD_REQUEST)

    monthly_income = float(data['monthly_income'])
    approved_limit = round_to_nearest_lakh(36 * monthly_income)

    customer = Customer.objects.create(
        first_name=data['first_name'],
        last_name=data['last_name'],
        age=int(data['age']),
        phone_number=str(data['phone_number']),
        monthly_income=monthly_income,
        approved_limit=approved_limit,
        current_debt=0.0
    )
    ser = CustomerSerializer(customer)
    return Response(ser.data, status=status.HTTP_201_CREATED)

@api_view(['POST'])
def check_eligibility(request):
    data = request.data
    required = ['customer_id', 'loan_amount', 'interest_rate', 'tenure']
    for k in required:
        if k not in data:
            return Response({'error': f'{k} is required'}, status=status.HTTP_400_BAD_REQUEST)

    customer = get_object_or_404(Customer, customer_id=int(data['customer_id']))
    eligibility = get_eligibility(
        customer,
        float(data['loan_amount']),
        float(data['interest_rate']),
        int(data['tenure'])
    )
    return Response({'customer_id': customer.customer_id, **eligibility})

@api_view(['POST'])
def create_loan(request):
    data = request.data
    customer = get_object_or_404(Customer, customer_id=int(data['customer_id']))
    eligibility = get_eligibility(
        customer,
        float(data['loan_amount']),
        float(data['interest_rate']),
        int(data['tenure'])
    )

    if not eligibility['approval']:
        return Response({
            'loan_id': None,
            'customer_id': customer.customer_id,
            'loan_approved': False,
            'message': eligibility['message'],
            'monthly_installment': None
        }, status=status.HTTP_200_OK)

    monthly_installment = eligibility['monthly_installment']
    with transaction.atomic():
        loan = Loan.objects.create(
            customer=customer,
            loan_amount=float(data['loan_amount']),
            tenure=int(data['tenure']),
            interest_rate=eligibility['corrected_interest_rate'],
            monthly_repayment=monthly_installment,
            emis_paid_on_time=0,
            start_date=date.today(),
            end_date=None,
            active=True
        )
        customer.current_debt += float(data['loan_amount'])
        customer.save()

    return Response({
        'loan_id': loan.loan_id,
        'customer_id': customer.customer_id,
        'loan_approved': True,
        'message': 'Loan approved and created',
        'monthly_installment': round(monthly_installment, 2)
    }, status=status.HTTP_201_CREATED)

@api_view(['GET'])
def view_loan(request, loan_id):
    loan = get_object_or_404(Loan, loan_id=int(loan_id))
    customer = loan.customer
    return Response({
        'loan_id': loan.loan_id,
        'customer': {
            'customer_id': customer.customer_id,
            'first_name': customer.first_name,
            'last_name': customer.last_name,
            'phone_number': customer.phone_number,
            'age': customer.age
        },
        'loan_amount': loan.loan_amount,
        'interest_rate': loan.interest_rate,
        'monthly_installment': round(loan.monthly_repayment, 2),
        'tenure': loan.tenure
    })

@api_view(['GET'])
def view_loans_by_customer(request, customer_id):
    customer = get_object_or_404(Customer, customer_id=int(customer_id))
    loans = customer.loans.filter(active=True)
    items = []
    for l in loans:
        items.append({
            'loan_id': l.loan_id,
            'loan_amount': l.loan_amount,
            'interest_rate': l.interest_rate,
            'monthly_installment': round(l.monthly_repayment, 2),
            'repayments_left': l.tenure
        })
    return Response(items)

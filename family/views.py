from datetime import datetime

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect
from django.views.decorators.cache import never_cache
from django.utils import timezone

from family.models import FamilyMembers, Expenses


@login_required
@never_cache
def add_family(request):
    return render(request, 'family/add_family.html')


@login_required
@never_cache
def adding_member(request):
    income = request.POST.get('income')

    if income == '':
        context = {
            'null': True
        }
        return render(request, 'family/add_family.html', context)

    family_mem = FamilyMembers()
    family_mem.firstname = request.POST.get('firstname')
    family_mem.age = request.POST.get('age')
    family_mem.income = float(income)
    family_mem.familyLead = request.user
    family_mem.save()

    messages.success(request, 'Family Member Added ✅')

    return redirect('addfamily')


@login_required
@never_cache
def seefamily(request):
    family_member = FamilyMembers.objects.filter(
        familyLead=request.user
    )

    return render(
        request,
        'family/seefamily.html',
        {'data': family_member}
    )


@login_required
@never_cache
def update_family_mem(request, id):
    family_mem = get_object_or_404(
        FamilyMembers,
        id=id,
        familyLead=request.user
    )

    if request.method == 'POST':
        family_mem.firstname = request.POST['firstname']
        family_mem.age = request.POST['age']
        family_mem.income = float(request.POST['income'])
        family_mem.save()

        messages.success(request, 'Member updated successfully!')

        return redirect('seefamily')

    return render(
        request,
        'family/update_family.html',
        {'data': family_mem}
    )


@login_required
@never_cache
def delete_family_mem(request, id):
    family_mem = get_object_or_404(
        FamilyMembers,
        id=id,
        familyLead=request.user
    )

    family_mem.delete()

    messages.success(request, 'Member deleted successfully!')

    return redirect('seefamily')


@login_required
@never_cache
def add_expenses(request):
    redirect_data = FamilyMembers.objects.filter(
        familyLead=request.user
    )

    if request.method == 'POST':
        try:
            family_mem = FamilyMembers.objects.get(
                firstname=request.POST.get('name'),
                familyLead=request.user
            )

            exp = Expenses()
            exp.familyLead = request.user
            exp.name = family_mem
            exp.purpose = request.POST.get('purpose')
            exp.expense = float(request.POST.get('expense'))

            date_from_user = request.POST.get('date')
            exp.date = datetime.strptime(
                date_from_user,
                '%Y-%m-%d'
            )

            exp.save()

            messages.success(
                request,
                'Expense added successfully! ✅'
            )

            return redirect('addexpense')

        except FamilyMembers.DoesNotExist:
            messages.error(
                request,
                'Family member not found!'
            )

        except ValueError:
            messages.error(
                request,
                'Invalid date or expense amount!'
            )

    return render(
        request,
        'family/add_expense.html',
        {'data': redirect_data}
    )


@login_required
@never_cache
def view_expenses(request):
    expenses = Expenses.objects.filter(
        familyLead=request.user
    ).order_by('-date')

    total_expense = sum(
        exp.expense for exp in expenses
    )

    context = {
        'expenses': expenses,
        'total_expense': total_expense
    }

    return render(
        request,
        'family/view_expense.html',
        context
    )


@login_required
@never_cache
def update_expense(request, id):
    expense = get_object_or_404(
        Expenses,
        id=id,
        familyLead=request.user
    )

    if request.method == 'POST':
        expense.purpose = request.POST['purpose']
        expense.expense = float(request.POST['expense'])

        date_from_user = request.POST.get('date')
        expense.date = datetime.strptime(
            date_from_user,
            '%Y-%m-%d'
        )

        expense.save()

        messages.success(
            request,
            'Expense updated successfully!'
        )

        return redirect('viewexpense')

    return render(
        request,
        'family/update_expense.html',
        {'data': expense}
    )


@login_required
@never_cache
def delete_expense(request, id):
    expense = get_object_or_404(
        Expenses,
        id=id,
        familyLead=request.user
    )

    expense.delete()

    messages.success(
        request,
        'Expense deleted successfully!'
    )

    return redirect('viewexpense')


@login_required
@never_cache
def monthly_report(request):
    now = timezone.now()

    selected_year = now.year
    selected_month = now.month

    if request.method == 'POST':
        selected_year = int(request.POST.get('year'))
        selected_month = int(request.POST.get('month'))

    expenses = Expenses.objects.filter(
        familyLead=request.user,
        date__year=selected_year,
        date__month=selected_month
    ).order_by('-date')

    total_expense = sum(
        exp.expense for exp in expenses
    )

    years = range(2020, now.year + 1)

    months = [
        'January', 'February', 'March',
        'April', 'May', 'June',
        'July', 'August', 'September',
        'October', 'November', 'December'
    ]

    context = {
        'expenses': expenses,
        'total_expense': total_expense,
        'report_type': 'Monthly',
        'start_year': selected_year,
        'years': years,
        'start_month': selected_month,
        'months': months,
        'records': expenses,
        'norecords': 'No records found'
        if not expenses else ''
    }

    return render(
        request,
        'family/monthly_report.html',
        context
    )


@login_required
@never_cache
def yearly_report(request):
    now = timezone.now()

    selected_year = now.year

    if request.method == 'POST':
        selected_year = int(request.POST.get('year'))

    expenses = Expenses.objects.filter(
        familyLead=request.user,
        date__year=selected_year
    ).order_by('-date')

    total_expense = sum(
        exp.expense for exp in expenses
    )

    years = range(2020, now.year + 1)

    context = {
        'expenses': expenses,
        'total_expense': total_expense,
        'report_type': 'Yearly',
        'start_year': selected_year,
        'years': years,
        'records': expenses,
        'norecords': 'No records found'
        if not expenses else ''
    }

    return render(
        request,
        'family/yearly_report.html',
        context
    )


@login_required
@never_cache
def total_expense(request):
    now = timezone.now()

    selected_year = now.year
    selected_month = now.month

    if request.method == 'POST':
        selected_year = int(request.POST.get('year'))
        selected_month = int(request.POST.get('month'))

    expenses = Expenses.objects.filter(
        familyLead=request.user,
        date__year=selected_year,
        date__month=selected_month
    ).order_by('-date')

    total_expense = sum(
        exp.expense for exp in expenses
    )

    yearly_expenses = Expenses.objects.filter(
        familyLead=request.user,
        date__year=selected_year
    )

    year_total = sum(
        exp.expense for exp in yearly_expenses
    )

    years = range(2020, now.year + 1)

    months = [
        'January', 'February', 'March',
        'April', 'May', 'June',
        'July', 'August', 'September',
        'October', 'November', 'December'
    ]

    context = {
        'expenses': expenses,
        'total_expense': total_expense,
        'year_total': year_total,
        'years': years,
        'months': months,
        'start_year': selected_year,
        'start_month': selected_month,
        'records': expenses,
        'norecords': 'No records found'
        if not expenses else ''
    }

    return render(
        request,
        'family/total_expense.html',
        context
    )
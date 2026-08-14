"""
Static Loader — Loads BusinessConcepts from the static Python catalog.

This loader reads the predefined BusinessConcept instances from
the static catalog module. It is side-effect-free and deterministic.
"""

from app.knowledge.bootstrap.business_concepts import (
    FINANCE_ASSET,
    FINANCE_BUDGET,
    FINANCE_COST,
    FINANCE_DISCOUNT_AMOUNT,
    FINANCE_DISCOUNT_RATE,
    FINANCE_EBIT,
    FINANCE_EBITDA,
    FINANCE_EXPENSE,
    FINANCE_GROSS_MARGIN_RATE,
    FINANCE_GROSS_PROFIT,
    FINANCE_INVOICE,
    FINANCE_INVOICE_AMOUNT,
    FINANCE_LIABILITY,
    FINANCE_NET_MARGIN_RATE,
    FINANCE_NET_PROFIT,
    FINANCE_OPERATING_MARGIN_RATE,
    FINANCE_OPERATING_PROFIT,
    FINANCE_PAYMENT,
    FINANCE_PAYMENT_AMOUNT,
    FINANCE_PROFIT,
    FINANCE_REVENUE,
    FINANCE_TAX_AMOUNT,
    FINANCE_TAX_RATE,
    HR_AGE,
    HR_DEPARTMENT,
    HR_EMPLOYEE,
    HR_EMPLOYEE_ID,
    HR_EMPLOYEE_NAME,
    HR_SALARY,
)


class StaticLoader:
    """
    Loads BusinessConcepts from the static Python catalog.

    This loader produces a deterministic tuple of BusinessConcept
    instances from the predefined catalog in business_concepts.py.
    """

    def load(self) -> tuple:
        return (
            FINANCE_REVENUE,
            FINANCE_COST,
            FINANCE_EXPENSE,
            FINANCE_PROFIT,
            FINANCE_GROSS_PROFIT,
            FINANCE_OPERATING_PROFIT,
            FINANCE_EBIT,
            FINANCE_EBITDA,
            FINANCE_NET_PROFIT,
            FINANCE_GROSS_MARGIN_RATE,
            FINANCE_OPERATING_MARGIN_RATE,
            FINANCE_NET_MARGIN_RATE,
            FINANCE_TAX_AMOUNT,
            FINANCE_TAX_RATE,
            FINANCE_DISCOUNT_AMOUNT,
            FINANCE_DISCOUNT_RATE,
            FINANCE_INVOICE,
            FINANCE_INVOICE_AMOUNT,
            FINANCE_PAYMENT,
            FINANCE_PAYMENT_AMOUNT,
            FINANCE_BUDGET,
            FINANCE_ASSET,
            FINANCE_LIABILITY,
            HR_SALARY,
            HR_EMPLOYEE,
            HR_DEPARTMENT,
            HR_AGE,
            HR_EMPLOYEE_ID,
            HR_EMPLOYEE_NAME,
        )
